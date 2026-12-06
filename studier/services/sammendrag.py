"""Sammendrag og begrepsliste for et notat (FR-36). Eneste sted som skriver `Sammendrag` (AD-1).

Raden lages av `last_opp` (`venter`) i samme transaksjon som notatet. Nettleseren
driver den videre med `kjor_sammendrag`, ett kall om gangen, som jobbene i AD-9:
raden tas med `i_gang`, `venter` blir `lager` og committes før KI-kallet, og
resultatet lagres etter det. Ingen `ki`-kall mens en transaksjon er åpen (AD-19).
Fristen er den samme som for quizer, 120 s fra `startet` (FR-15). Filinnhold
lagres aldri utenom selve sammendraget, og logges aldri.
"""

import logging
from datetime import timedelta

from django.utils import timezone

import ki
from studier.models import Feilkode, Notat, Sammendrag, Sammendragstatus
from studier.services.generering import TIDSFRIST

logger = logging.getLogger(__name__)

SLUTTSTATUSER = (Sammendragstatus.FERDIG, Sammendragstatus.FEILET)
MAKS_STEG = 3  # venter/lager i runde 1, og lager i runde 2


def opprett_sammendrag(notat):
    """Notatets sammendrag, eller en ny rad i `venter`. Kalles av `last_opp` og fra S7."""
    sammendrag, _ = Sammendrag.objects.get_or_create(notat_id=notat.pk)
    return sammendrag


def prov_igjen(notat):
    """«Lag sammendrag» og «Prøv igjen» på S7: lager raden, eller setter en feilet rad tilbake til `venter`.

    En rad som er i gang eller ferdig, endres ikke. Gir raden.
    """
    sammendrag = opprett_sammendrag(notat)
    Sammendrag.objects.filter(pk=sammendrag.pk, status=Sammendragstatus.FEILET).update(
        status=Sammendragstatus.VENTER,
        feilkode="",
        runde=1,
        startet=None,
        i_gang=False,
    )
    sammendrag.refresh_from_db()
    return sammendrag


def utlop(sammendrag_id):
    """Setter en `lager`-rad som har stått i over `TIDSFRIST` sekunder, til `feilet`/`timeout`."""
    grense = timezone.now() - timedelta(seconds=TIDSFRIST)
    if Sammendrag.objects.filter(
        pk=sammendrag_id, status=Sammendragstatus.LAGER, startet__lt=grense
    ).update(status=Sammendragstatus.FEILET, feilkode=Feilkode.TIMEOUT, i_gang=False):
        logger.warning(
            "Sammendrag %s feilet med koden %s.", sammendrag_id, Feilkode.TIMEOUT
        )


def _feilet(sammendrag_id, kode):
    Sammendrag.objects.filter(pk=sammendrag_id, status=Sammendragstatus.LAGER).update(
        status=Sammendragstatus.FEILET, feilkode=kode
    )
    logger.warning("Sammendrag %s feilet med koden %s.", sammendrag_id, kode)


def _lag(sammendrag):
    innhold = ki.les_fil(sammendrag.notat.fil.path)
    gjenstaende = TIDSFRIST - (timezone.now() - sammendrag.startet).total_seconds()
    if gjenstaende <= 0:
        raise ki.KIFeil(Feilkode.TIMEOUT, "fristen er ute før sammendraget")
    utkast = ki.oppsummer(innhold, timeout=gjenstaende)
    Sammendrag.objects.filter(pk=sammendrag.pk, status=Sammendragstatus.LAGER).update(
        status=Sammendragstatus.FERDIG,
        feilkode="",
        sprak=utkast.sprak,
        tekst="\n\n".join(utkast.avsnitt),
        begreper=[
            {"begrep": b.begrep, "forklaring": b.forklaring} for b in utkast.begreper
        ],
        modell=utkast.modell,
        prompt_versjon=utkast.prompt_versjon,
        testmodus=utkast.testmodus,
    )


def kjor_sammendrag(sammendrag_id):
    """Kjører ett steg: hele KI-kallet. Gir `True` hvis et steg ble kjørt.

    Raden tas med `i_gang`, så to samtidige kall (to faner, eller S7 og S8b)
    aldri kaller KI for samme sammendrag. Er raden ferdig, feilet eller i gang
    et annet sted, gjøres ingenting. Formatfeil i runde 1 gir én runde til (FR-13).
    """
    utlop(sammendrag_id)
    sammendrag = Sammendrag.objects.filter(pk=sammendrag_id).first()
    if sammendrag is None or sammendrag.status in SLUTTSTATUSER:
        return False
    status = sammendrag.status
    # Raden tas og settes til `lager` i samme UPDATE, som committes før KI-kallet
    # (AD-19). Krasjer prosessen etterpå, står raden i `lager` med `startet`, og
    # `utlop` gir `timeout` etter fristen. Den blir aldri stående i `venter` med `i_gang`.
    felter = {"i_gang": True}
    if status == Sammendragstatus.VENTER:
        felter.update(status=Sammendragstatus.LAGER, startet=timezone.now())
    if not Sammendrag.objects.filter(
        pk=sammendrag_id, status=status, i_gang=False
    ).update(**felter):
        return False
    try:
        sammendrag = Sammendrag.objects.select_related("notat").get(pk=sammendrag_id)
        if sammendrag.status != Sammendragstatus.LAGER:
            return True
        try:
            _lag(sammendrag)
        except ki.KIFeil as feil:
            if feil.kode == Feilkode.FORMAT and sammendrag.runde == 1:
                logger.info(
                    "Sammendrag %s hadde feil format i runde 1. Lager på nytt.",
                    sammendrag_id,
                )
                Sammendrag.objects.filter(
                    pk=sammendrag_id, status=Sammendragstatus.LAGER
                ).update(runde=2)
            else:
                _feilet(sammendrag_id, feil.kode)
    except Sammendrag.DoesNotExist:
        # Notatet er slettet midt i steget.
        return True
    except Exception as feil:  # noqa: BLE001 Kortet skal aldri bli stående.
        logger.error(
            "Sammendrag %s fikk en uventet feil: %s.",
            sammendrag_id,
            type(feil).__name__,
        )
        _feilet(sammendrag_id, Feilkode.API_FEIL)
    finally:
        Sammendrag.objects.filter(pk=sammendrag_id).update(i_gang=False)
    return True


def lag_synkront(notat):
    """Lager sammendraget uten HTMX, med det samme steget (brukes av seed).

    Gir `Sammendrag`, eller hever `KIFeil(feilkode)` når det feiler.
    """
    sammendrag = prov_igjen(notat)
    for _ in range(MAKS_STEG):
        kjor_sammendrag(sammendrag.pk)
        sammendrag.refresh_from_db()
        if sammendrag.status == Sammendragstatus.FERDIG:
            return sammendrag
        if sammendrag.status == Sammendragstatus.FEILET:
            raise ki.KIFeil(sammendrag.feilkode or Feilkode.API_FEIL)
    raise ki.KIFeil(Feilkode.API_FEIL, f"sammendrag {sammendrag.pk} ble ikke ferdig")


def for_notater(notater):
    """`{notat_id: Sammendrag}` for notatene som har et sammendrag, i én spørring."""
    ider = [notat.pk if isinstance(notat, Notat) else notat for notat in notater]
    return {s.notat_id: s for s in Sammendrag.objects.filter(notat_id__in=ider)}
