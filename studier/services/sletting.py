"""Sletting av et notat og av filer (FR-10, AD-14).

Sammen med `services.emner.slett_emne` eneste sted som sletter `Notat`, `Quiz`,
`Okt` eller `Feilbankrad`. En quiz kan ikke slettes alene.
"""

import logging

from django.core.files.storage import default_storage
from django.db import transaction

from studier.models import Notat, Okt, Oktstatus, Okttype, Sporsmal, Svar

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


def _fjern_fra_emneovinger(emne_id, sporsmal_ider):
    """Fjerner spørsmålene fra øvingene for hele emnet (tom `notat`), unntaket i AD-16.

    En levert økt får `poengsum` og `antall` regnet på nytt fra svarene som er
    igjen. En økt uten spørsmål igjen slettes.
    """
    tomme = []
    for okt in Okt.objects.filter(
        emne_id=emne_id, notat__isnull=True, type=Okttype.OVING
    ).only("pk", "status", "innhold"):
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
            _fjern_fra_emneovinger(rad["emne_id"], sporsmal_ider)
        Notat.objects.filter(pk=notat.pk).delete()
        filnavn = [rad["fil"]] if rad["fil"] else []
        pk = notat.pk

        def etter_commit():
            logger.info("Notat %s slettet.", pk)
            slett_filer(filnavn)

        transaction.on_commit(etter_commit, robust=True)
