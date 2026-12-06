"""
KI-adapteren: fil inn, sjekket quizutkast eller sammendrag ut.

`ki` kjenner ikke databasen og importerer aldri fra `studier` eller `kontoer`.
`er_testmodus()` er eneste kilde til om appen kjører i testmodus (AD-12).
"""

from django.conf import settings

from .feil import KIFeil
from .fil import Innhold, bilde_ok, les_fil, pptx_ok
from .format import QuizUtkast, sjekk
from .generering import PROMPT_VERSJON, RaattSvar, generer, visningsnavn
from .oppsummering import (
    OPPSUMMERING_VERSJON,
    Begrep,
    SammendragUtkast,
    oppsummer,
)

__all__ = [
    "OPPSUMMERING_VERSJON",
    "PROMPT_VERSJON",
    "Begrep",
    "Innhold",
    "KIFeil",
    "QuizUtkast",
    "RaattSvar",
    "SammendragUtkast",
    "bilde_ok",
    "er_testmodus",
    "generer",
    "les_fil",
    "oppsummer",
    "pptx_ok",
    "sjekk",
    "testmodus_forsinkelse",
    "tving_testmodus",
    "visningsnavn",
]

_SANNE_VERDIER = frozenset({"1", "true", "yes", "on"})

_tvunget = False


def tving_testmodus():
    """Slår testmodus på for resten av prosessen, uansett miljø. Brukes av tester og seed.

    Da er også forsinkelsen i testmodus 0, så tester, CI og seed ikke venter (AD-12).
    """
    global _tvunget
    _tvunget = True


def er_testmodus():
    """Sann når testmodus er tvunget, `TESTMODUS` er sann, eller API-nøkkelen mangler."""
    if _tvunget:
        return True
    verdi = str(getattr(settings, "TESTMODUS", "") or "").strip().lower()
    if verdi in _SANNE_VERDIER:
        return True
    nokkel = str(getattr(settings, "ANTHROPIC_API_KEY", "") or "").strip()
    return not nokkel


def testmodus_forsinkelse():
    """Sekunder `generer` venter før mock-svaret i testmodus (D6, MAR-05, AD-12).

    `oppsummer` venter like lenge, men høyst `oppsummering.MAKS_FORSINKELSE`.

    `TESTMODUS_FORSINKELSE` (standard 10). Ugyldig verdi gir 10, negativ gir 0,
    og over 60 gir 60, så genereringen aldri kommer nær fristen på 120 s.
    Etter `tving_testmodus()` er den alltid 0.
    """
    if _tvunget:
        return 0.0
    try:
        sekunder = float(str(getattr(settings, "TESTMODUS_FORSINKELSE", "10") or "10"))
    except ValueError:
        return 10.0
    return min(max(sekunder, 0.0), 60.0)
