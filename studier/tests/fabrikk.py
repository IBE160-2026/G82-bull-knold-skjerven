"""Lager testdata direkte med ORM-en. Bare for tester."""

import re

from django.contrib.auth import get_user_model
from django.utils import timezone

from studier.models import (
    Alternativ,
    Emne,
    Feilbankrad,
    Genereringsjobb,
    Notat,
    Okt,
    Oktstatus,
    Okttype,
    Quiz,
    Sammendrag,
    Sammendragstatus,
    Sporsmal,
    Svar,
    Zipopplasting,
)


def lag_bruker(email="ola@eks.no"):
    return get_user_model().objects.create_user(email, "hemmelig-passord")


def lag_kjede(bruker, emnenavn="HTML", zip=False):
    """Én rad av hver modell i `studier`, alle eid av `bruker`.

    Med `zip=True` hører jobben til en `Zipopplasting` (FR-33), som også er med i svaret.
    """
    emne = Emne.objects.create(eier=bruker, navn=emnenavn)
    notat = Notat.objects.create(
        emne=emne,
        fil=f"notater/{bruker.pk}/test.pdf",
        originalnavn="forelesning.pdf",
        navn="forelesning",
        filtype="pdf",
        storrelse=1234,
    )
    zipopplasting = (
        Zipopplasting.objects.create(emne=emne, vanskelighetsgrad="middels", antall=3)
        if zip
        else None
    )
    jobb = Genereringsjobb.objects.create(
        notat=notat, vanskelighetsgrad="middels", antall=3, zipopplasting=zipopplasting
    )
    quiz = Quiz.objects.create(
        notat=notat,
        jobb=jobb,
        vanskelighetsgrad="middels",
        sprak="nb",
        modell="claude-sonnet-5-5",
        prompt_versjon="1",
    )
    sporsmal = Sporsmal.objects.create(
        quiz=quiz, tekst="Hva står HTML for?", begrunnelse="Det er standard."
    )
    riktig = Alternativ.objects.create(
        sporsmal=sporsmal, tekst="HyperText Markup Language", er_riktig=True
    )
    Alternativ.objects.create(sporsmal=sporsmal, tekst="High Tech Modern Language")
    okt = Okt.objects.create(notat=notat, quiz=quiz, type=Okttype.FORSOK)
    svar = Svar.objects.create(okt=okt, sporsmal=sporsmal, alternativ=riktig)
    feilbankrad = Feilbankrad.objects.create(sporsmal=sporsmal)
    sammendrag = Sammendrag.objects.create(
        notat=notat,
        status=Sammendragstatus.FERDIG,
        sprak="nb",
        tekst="HTML gir struktur.\n\nSemantikk gir mening.",
        begreper=[{"begrep": "HTML", "forklaring": "Språket for struktur."}],
        modell="claude-sonnet-5-5",
        prompt_versjon="1",
    )
    kjede = {
        Emne: emne,
        Notat: notat,
        Genereringsjobb: jobb,
        Quiz: quiz,
        Sporsmal: sporsmal,
        Alternativ: riktig,
        Okt: okt,
        Svar: svar,
        Feilbankrad: feilbankrad,
        Sammendrag: sammendrag,
    }
    if zip:
        kjede[Zipopplasting] = zipopplasting
    return kjede


def lag_olas(bruker, zip=False):
    """`lag_kjede` med innhold i økten, og et levert forsøk med ett feil svar."""
    kjede = lag_kjede(bruker, zip=zip)
    sporsmal = kjede[Sporsmal]
    alternativer = list(
        sporsmal.alternativer.order_by("pk").values_list("pk", flat=True)
    )
    innhold = [{"sporsmal": sporsmal.pk, "alternativer": alternativer}]
    okt = kjede[Okt]
    okt.innhold = innhold
    okt.save(update_fields=["innhold"])
    feil = sporsmal.alternativer.get(er_riktig=False)
    levert = Okt.objects.create(
        notat=kjede[Notat],
        quiz=kjede[Quiz],
        type=okt.type,
        status=Oktstatus.LEVERT,
        levert_tidspunkt=timezone.now(),
        poengsum=0,
        antall=1,
        innhold=innhold,
    )
    Svar.objects.create(okt=levert, sporsmal=sporsmal, alternativ=feil)
    return {**kjede, "levert": levert, "feil": feil}


def godta(*brukere):
    """Godtatte vilkår, så VilkarMiddleware ikke svarer i stedet for viewet."""
    for bruker in brukere:
        bruker.vilkar_godtatt = timezone.now()
        bruker.save(update_fields=["vilkar_godtatt"])


FASITBOKS = re.compile(
    r'(<details\b[^>]*\bclass="fasitboks[^"]*"[^>]*>).*?</details>', re.DOTALL
)


def _del_boks(html, navn):
    """Deler resultatsiden i (siden uten begge boksene, boksen `navn` eller None).

    Resultatsiden har høyst én «Se fasit for feil svar» (`data-boks="feil"`, eller uten
    `data-boks`) og høyst én «Vis riktige svar» (`data-boks="riktige"`). Ingen av dem er
    åpne fra start.
    """
    treff = list(FASITBOKS.finditer(html))
    for t in treff:
        assert not re.search(r"\sopen\b", t.group(1)), "boksen er åpen"
    valgt = [
        t for t in treff if ('data-boks="riktige"' in t.group(1)) == (navn == "riktige")
    ]
    assert len(valgt) <= 1, f"{len(valgt)} bokser av typen {navn}"
    return FASITBOKS.sub("", html), (valgt[0].group() if valgt else None)


def del_fasitboks(html):
    """(siden uten boksene, «Se fasit for feil svar» eller None) (FR-35, AD-20)."""
    return _del_boks(html, "feil")


def del_riktigboks(html):
    """(siden uten boksene, «Vis riktige svar» eller None) (brukertest 6.5, F2)."""
    return _del_boks(html, "riktige")
