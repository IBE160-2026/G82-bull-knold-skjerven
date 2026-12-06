"""Sletting av et notat, en quiz, en konto og filer (FR-10, FR-34, FR-38, AD-14).

Sammen med `services.emner.slett_emne` eneste sted som sletter `Notat`, `Quiz`,
`Okt`, `Feilbankrad` eller `Bruker`.
"""

import logging

from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.db import transaction
from django.db.models import Q

from studier.models import (
    Emne,
    Genereringsjobb,
    Notat,
    Okt,
    Oktstatus,
    Okttype,
    Quiz,
    Sporsmal,
    Svar,
)

logger = logging.getLogger(__name__)


def slett_filer(filnavn):
    """Sletter filene. En fil som mangler eller ikke kan slettes, hoppes over (AD-14).

    Brukes etter commit av `slett_notat` og `slett_emne`, og av `last_opp` når lagringen feiler.
    """
    for navn in filnavn:
        try:
            default_storage.delete(navn)
        except Exception:  # Én feil skal aldri stoppe resten av filene.
            logger.warning("Kunne ikke slette fila %s.", navn, exc_info=True)


def _fjern_fra_ovinger(okter, sporsmal_ider):
    """Fjerner spørsmålene fra øvingene i `okter`, unntaket i AD-16.

    En levert økt får `poengsum` og `antall` regnet på nytt fra svarene som er
    igjen. En økt uten spørsmål igjen slettes.
    """
    tomme = []
    for okt in okter.filter(type=Okttype.OVING).only("pk", "status", "innhold"):
        innhold = [rad for rad in okt.innhold if rad["sporsmal"] not in sporsmal_ider]
        if len(innhold) == len(okt.innhold):
            continue
        if not innhold:
            tomme.append(okt.pk)
            continue
        felt = {"innhold": innhold}
        if okt.status == Oktstatus.LEVERT:
            felt["poengsum"] = Svar.objects.filter(
                okt_id=okt.pk,
                sporsmal_id__in=[rad["sporsmal"] for rad in innhold],
                alternativ__er_riktig=True,
            ).count()
            felt["antall"] = len(innhold)
        Okt.objects.filter(pk=okt.pk).update(**felt)
    if tomme:
        Okt.objects.filter(pk__in=tomme).delete()


def slett_notat(notat):
    """Sletter `notat` med quizer, jobber, forsøk, svar og feilbankrader (cascade), og fila etter commit (FR-10, AD-14).

    Spørsmålene fra notatet fjernes først fra øvingene for hele emnet, så andre
    notater og dekningsgraden deres er uendret (FR-10). Er notatet alt slettet,
    gjør funksjonen ingenting.
    """
    with transaction.atomic():
        rad = Notat.objects.filter(pk=notat.pk).values("emne_id", "fil").first()
        if rad is None:
            return
        sporsmal_ider = set(
            Sporsmal.objects.filter(quiz__notat_id=notat.pk).values_list(
                "pk", flat=True
            )
        )
        if sporsmal_ider:
            # Notatets egne øvinger slettes med notatet (cascade).
            _fjern_fra_ovinger(
                Okt.objects.filter(emne_id=rad["emne_id"], notat__isnull=True),
                sporsmal_ider,
            )
        Notat.objects.filter(pk=notat.pk).delete()
        filnavn = [rad["fil"]] if rad["fil"] else []
        pk = notat.pk

        def etter_commit():
            logger.info("Notat %s slettet.", pk)
            slett_filer(filnavn)

        transaction.on_commit(etter_commit, robust=True)


def slett_quiz(quiz):
    """Sletter `quiz` med spørsmål, forsøk, svar og feilbankrader (cascade) (FR-34, AD-14).

    Spørsmålene fjernes først fra øvingene for notatet og for hele emnet, så de
    andre quizene og dekningsgraden for spørsmålene deres er uendret. Jobben som
    laget quizen, blir stående, men `raatt_svar` tømmes, fordi den har teksten
    til quizen. Er quizen alt slettet, gjør funksjonen ingenting.
    """
    with transaction.atomic():
        rad = (
            Quiz.objects.filter(pk=quiz.pk)
            .values("notat_id", "notat__emne_id", "jobb_id")
            .first()
        )
        if rad is None:
            return
        sporsmal_ider = set(
            Sporsmal.objects.filter(quiz_id=quiz.pk).values_list("pk", flat=True)
        )
        if sporsmal_ider:
            _fjern_fra_ovinger(
                Okt.objects.filter(
                    Q(notat__isnull=True) | Q(notat_id=rad["notat_id"]),
                    emne_id=rad["notat__emne_id"],
                ),
                sporsmal_ider,
            )
        Quiz.objects.filter(pk=quiz.pk).delete()
        Genereringsjobb.objects.filter(pk=rad["jobb_id"]).update(raatt_svar="")
        pk = quiz.pk
        transaction.on_commit(lambda: logger.info("Quiz %s slettet.", pk), robust=True)


def slett_bruker(bruker):
    """Sletter kontoen til `bruker` med alle emnene og alt innhold i dem (FR-38, AD-14).

    Hvert emne slettes med `slett_emne`, så filene slettes etter commit, som ellers.
    Så slettes brukeren. Alt skjer i én transaksjon, så ingenting slettes hvis noe
    feiler. Andre brukeres data røres ikke.
    """
    # `emner` importerer `slett_filer` herfra, så importen må skje her.
    from studier.services.emner import slett_emne

    with transaction.atomic():
        # Låser brukerraden først. SQLite låser hele databasen (IMMEDIATE, AD-19).
        brukere = get_user_model().objects.select_for_update().filter(pk=bruker.pk)
        if brukere.first() is None:
            return
        for emne in Emne.objects.filter(eier_id=bruker.pk):
            slett_emne(emne)
        # Et notat som er lagt til mens løkka kjørte, slettes med brukeren (cascade).
        # Fila slettes etter commit, som de andre.
        filnavn = [
            navn
            for navn in Notat.objects.filter(emne__eier_id=bruker.pk).values_list(
                "fil", flat=True
            )
            if navn
        ]
        brukere.delete()
        pk = bruker.pk

        def etter_commit():
            logger.info("Bruker %s slettet.", pk)
            slett_filer(filnavn)

        transaction.on_commit(etter_commit, robust=True)
