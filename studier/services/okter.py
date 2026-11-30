"""Økter: forsøk på en quiz og øvingsøkter for et notat (AD-6, AD-16, AD-17). Eneste sted som lager `Okt` og skriver `Svar`.

`Okt.innhold` er `[{"sporsmal": id, "alternativer": [id, id, id]}, …]` i
visningsrekkefølge. Listen lages når økten opprettes og endres aldri etterpå.
Hos en øvingsøkt kommer `innhold` fra de åpne feilbankradene, sortert på
`Feilbankrad.opprettet`. Meldte spørsmål (FR-31) kommer ikke med i nye økter,
men står de alt i en påbegynt økt, blir de stående. `nr` (1-basert) brukes bare til navigering.
"""

import logging
import random

from django.db import IntegrityError, transaction
from django.utils import timezone

from studier.models import Okt, Oktstatus, Okttype, Svar
from studier.services.feilbank import apne_rader, registrer_svar

logger = logging.getLogger(__name__)


class SvarAvvist(ValueError):
    """`lagre_svar` lagret ingenting: spørsmålet eller alternativet passer ikke økten."""


class OktErLevert(SvarAvvist):
    """`lagre_svar` lagret ingenting fordi økten ikke er påbegynt lenger."""


class UbesvarteSporsmal(ValueError):
    """`lever_okt` leverte ikke: `nr` er numrene (1-basert) til spørsmålene uten svar."""

    def __init__(self, nr):
        self.nr = list(nr)
        super().__init__(f"Ubesvarte spørsmål: {self.nr}.")


def _pabegynt_forsok(quiz):
    return Okt.objects.filter(
        quiz=quiz, type=Okttype.FORSOK, status=Oktstatus.PABEGYNT
    ).first()


def _lag_innhold(quiz):
    """Spørsmålene som ikke er meldt, i quizens rekkefølge, hvert med alternativene stokket."""
    innhold = []
    for sporsmal in (
        quiz.sporsmal.ikke_meldt().order_by("id").prefetch_related("alternativer")
    ):
        alternativer = [alternativ.pk for alternativ in sporsmal.alternativer.all()]
        random.shuffle(alternativer)
        innhold.append({"sporsmal": sporsmal.pk, "alternativer": alternativer})
    return innhold


def _pabegynt_oving(notat):
    return Okt.objects.filter(
        notat=notat, type=Okttype.OVING, status=Oktstatus.PABEGYNT
    ).first()


def _lag_oving_innhold(notat):
    """Spørsmålene med åpen feilbankrad, eldste rad først, hvert med alternativene stokket.

    `apne_rader` utelater alt meldte spørsmål.
    """
    rader = (
        apne_rader(notat)
        .select_related("sporsmal")
        .prefetch_related("sporsmal__alternativer")
    )
    innhold = []
    for rad in rader:
        alternativer = [alt.pk for alt in rad.sporsmal.alternativer.all()]
        random.shuffle(alternativer)
        innhold.append({"sporsmal": rad.sporsmal_id, "alternativer": alternativer})
    return innhold


def start_eller_fortsett_okt(quiz=None, *, notat=None):
    """Den påbegynte økten, eller en ny (AD-6, AD-16). Nøyaktig én av `quiz` og `notat`.

    Med `quiz`: `forsok` med spørsmålene som ikke er meldt. Med `notat`: `oving`
    fra de åpne feilbankradene. Gir `None` (og ingenting lages) når den nye økten
    ville blitt tom og ingen økt er påbegynt: quizen har bare meldte spørsmål,
    eller feilbanken er tom. Kalles bare fra POST. To samtidige kall gir samme økt: den betingede unike
    begrensningen stopper den andre opprettelsen, og da hentes den første.
    """
    if (quiz is None) == (notat is None):
        raise ValueError("Gi nøyaktig én av quiz og notat.")
    if quiz is not None:
        hent = lambda: _pabegynt_forsok(quiz)
        felt = {"notat_id": quiz.notat_id, "quiz": quiz, "type": Okttype.FORSOK}
    else:
        hent = lambda: _pabegynt_oving(notat)
        felt = {"notat": notat, "quiz": None, "type": Okttype.OVING}
    try:
        with transaction.atomic():
            okt = hent()
            if okt is not None:
                return okt
            innhold = (
                _lag_innhold(quiz) if quiz is not None else _lag_oving_innhold(notat)
            )
            if not innhold:
                return None
            okt = Okt.objects.create(status=Oktstatus.PABEGYNT, innhold=innhold, **felt)
    except IntegrityError:
        okt = hent()
        if okt is None:
            raise
        return okt
    logger.info(
        "Økt %s startet for %s %s.",
        okt.pk,
        "quiz" if quiz is not None else "notat",
        quiz.pk if quiz is not None else notat.pk,
    )
    return okt


def element(okt, nr):
    """Elementet i `okt.innhold` for `nr` (1-basert), eller `None` for ukjent nr."""
    if (
        isinstance(nr, bool)
        or not isinstance(nr, int)
        or not 1 <= nr <= len(okt.innhold)
    ):
        return None
    return okt.innhold[nr - 1]


def besvarte(okt):
    """ID-ene til spørsmålene i økten som har et `Svar`."""
    return set(okt.svar.values_list("sporsmal_id", flat=True))


def forste_ubesvarte_i(innhold, svart):
    """nr (1-basert) for første spørsmål i `innhold` uten ID i `svart`, eller `None` når alle er besvart.

    Ren funksjon, så lister med mange økter kan bruke den uten én spørring per økt (AD-16).
    """
    return next(
        (nr for nr, rad in enumerate(innhold, start=1) if rad["sporsmal"] not in svart),
        None,
    )


def forste_ubesvarte(okt):
    """nr (1-basert) for første spørsmål uten svar, eller `None` når alle er besvart (AD-16).

    «Fortsett» går til spørsmålet, eller til Se over og lever (S10) ved `None` (D4).
    """
    return forste_ubesvarte_i(okt.innhold, besvarte(okt))


def fremdrift_tekst(innhold, svart):
    """Teksten på kortene for en påbegynt økt: spørsmålet man fortsetter på (D6.4, AD-16).

    «spørsmål 5 av 10» når spørsmål 5 er det første uten svar, ellers «alle 10 besvart».
    """
    nr = forste_ubesvarte_i(innhold, svart)
    if nr is None:
        return f"alle {len(innhold)} besvart"
    return f"spørsmål {nr} av {len(innhold)}"


def lagre_svar(okt, sporsmal, alternativ):
    """Lagrer eller endrer svaret på `sporsmal` i økten (AD-17). Eneste sted som skriver `Svar`.

    Hever `OktErLevert` hvis økten ikke er påbegynt, og `SvarAvvist` hvis
    spørsmålet ikke står i `okt.innhold` eller alternativet ikke hører til det.
    """
    rad = next((r for r in okt.innhold if r["sporsmal"] == sporsmal.pk), None)
    if rad is None:
        raise SvarAvvist(f"Spørsmål {sporsmal.pk} står ikke i økt {okt.pk}.")
    if (
        alternativ.sporsmal_id != sporsmal.pk
        or alternativ.pk not in rad["alternativer"]
    ):
        raise SvarAvvist(
            f"Alternativ {alternativ.pk} hører ikke til spørsmål {sporsmal.pk}."
        )
    naa = timezone.now()
    with transaction.atomic():
        # Første skriving sjekker statusen og tar skrivelåsen, så en samtidig
        # levering ikke kan komme mellom sjekken og svaret.
        oppdatert = Okt.objects.filter(pk=okt.pk, status=Oktstatus.PABEGYNT).update(
            sist_endret=naa
        )
        if not oppdatert:
            raise OktErLevert(f"Økt {okt.pk} er ikke påbegynt.")
        svar, _ = Svar.objects.update_or_create(
            okt=okt, sporsmal=sporsmal, defaults={"alternativ": alternativ}
        )
    okt.sist_endret = naa
    return svar


def lever_okt(okt):
    """Leverer økten (AD-18). Gir `True` hvis dette kallet leverte, `False` hvis den alt var levert.

    Hever `UbesvarteSporsmal` (og rulles tilbake) hvis et spørsmål mangler svar.
    Eneste sted som kaller `registrer_svar`, én gang per spørsmål i `okt.innhold`.
    """
    naa = timezone.now()
    with transaction.atomic():
        # Første skriving sjekker statusen og tar skrivelåsen, så to samtidige
        # leveringer ikke begge registrerer mot feilbanken.
        endret = Okt.objects.filter(pk=okt.pk, status=Oktstatus.PABEGYNT).update(
            status=Oktstatus.LEVERT, levert_tidspunkt=naa
        )
        if not endret:
            return False
        svar_per_sporsmal = {
            svar.sporsmal_id: svar
            for svar in Svar.objects.filter(okt=okt).select_related(
                "alternativ", "sporsmal"
            )
        }
        ubesvarte = [
            nr
            for nr, rad in enumerate(okt.innhold, start=1)
            if rad["sporsmal"] not in svar_per_sporsmal
        ]
        if ubesvarte:
            raise UbesvarteSporsmal(ubesvarte)
        poengsum = 0
        for rad in okt.innhold:
            svar = svar_per_sporsmal[rad["sporsmal"]]
            riktig = svar.alternativ.er_riktig
            poengsum += bool(riktig)
            svar.hendelse = registrer_svar(svar.sporsmal, riktig=riktig)
            svar.save(update_fields=["hendelse"])
        antall = len(okt.innhold)
        Okt.objects.filter(pk=okt.pk).update(poengsum=poengsum, antall=antall)
    okt.status = Oktstatus.LEVERT
    okt.levert_tidspunkt = naa
    okt.poengsum = poengsum
    okt.antall = antall
    logger.info("Økt %s levert: %s av %s.", okt.pk, poengsum, antall)
    return True
