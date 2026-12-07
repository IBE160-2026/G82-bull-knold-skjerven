"""Test med ekte modell på egne notater: sammendrag og quiz på tre nivåer, som appens jobb.

Bruker de samme funksjonene som jobben (`les_fil`, `generer` + `sjekk`, `oppsummer`) og
samme frist på 120 s. Kjøres fra prosjektroten med nøkkel i .env og TESTMODUS=0:

    uv run python scripts/test_ekte_modell.py ut.json notat1.pdf notat2.pdf

Koster API-kall (fire per fil). Skriver ikke ut nøkkel eller filinnhold, og lagrer svarene
i ut.json for manuell vurdering. Se avsnitt 8 i ki-kvalitet-6-4.md.
"""

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict

sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "farequiz.settings")
import django

django.setup()

from django.conf import settings

import ki

FRIST = 120
KALL = [
    ("sammendrag", None, None),
    ("quiz", "middels", 30),
    ("quiz", "lett", 10),
    ("quiz", "vanskelig", 10),
]


def ett_kall(innhold, art, nivaa, antall):
    start = time.monotonic()
    rad = {"art": art, "nivaa": nivaa, "antall": antall}
    try:
        if art == "sammendrag":
            utkast = ki.oppsummer(innhold, timeout=FRIST)
            rad.update(
                ok=True,
                sprak=utkast.sprak,
                modell=utkast.modell,
                testmodus=utkast.testmodus,
                avsnitt=list(utkast.avsnitt),
                begreper=[asdict(b) for b in utkast.begreper],
            )
        else:
            raatt = ki.generer(innhold, nivaa, antall, timeout=FRIST)
            utkast = ki.sjekk(raatt.tekst, antall)
            rad.update(
                ok=True,
                sprak=utkast.sprak,
                modell=utkast.modell,
                forhandslagret=utkast.forhandslagret,
                stoppgrunn=raatt.stoppgrunn,
                sporsmal=[asdict(s) for s in utkast.sporsmal],
            )
    except ki.KIFeil as feil:
        rad.update(ok=False, feil=str(feil), kode=getattr(feil, "kode", ""))
    rad["sekunder"] = round(time.monotonic() - start, 1)
    return rad


def ett_dokument(sti):
    navn = os.path.basename(sti)
    innhold = ki.les_fil(sti)
    res = {
        "fil": navn,
        "mb": round(os.path.getsize(sti) / 1e6, 1),
        "sendt_som": "hel PDF" if isinstance(innhold.data, bytes) else "tekst",
        "kall": [],
    }
    with ThreadPoolExecutor(max_workers=4) as pool:
        for rad in pool.map(lambda k: ett_kall(innhold, *k), KALL):
            res["kall"].append(rad)
            status = "OK" if rad["ok"] else f"FEIL {rad.get('kode')}"
            n = len(rad.get("sporsmal", rad.get("avsnitt", [])))
            print(
                f"{navn[:40]:40} {rad['art']:10} {rad['nivaa'] or '':9} {status:10} {n:3} {rad['sekunder']:6} s",
                flush=True,
            )
    return res


def main():
    assert not ki.er_testmodus(), "testmodus er på: sjekk .env"
    print(
        "modell:",
        settings.KI_MODELL,
        "| prompt:",
        ki.PROMPT_VERSJON,
        "| sammendrag:",
        ki.OPPSUMMERING_VERSJON,
    )
    ut, filer = sys.argv[1], sys.argv[2:]
    with ThreadPoolExecutor(max_workers=3) as pool:
        resultater = list(pool.map(ett_dokument, filer))
    meta = {
        "modell": settings.KI_MODELL,
        "prompt_versjon": ki.PROMPT_VERSJON,
        "oppsummering_versjon": ki.OPPSUMMERING_VERSJON,
        "tid": time.strftime("%Y-%m-%d %H:%M"),
    }
    with open(ut, "w", encoding="utf-8") as f:
        json.dump(
            {"meta": meta, "dokumenter": resultater},
            f,
            ensure_ascii=False,
            indent=1,
            default=str,
        )


if __name__ == "__main__":
    main()
