"""Små testfiler laget i koden: PPTX og bilder (spec-pptx-og-bilder).

Brukes av testene i `ki`, `studier` og `farequiz`, så store binærfiler ikke
trenger å ligge i repoet.
"""

import io
import random

import pptx
from PIL import Image
from pptx.util import Inches


def lag_pptx(lysbilder, notater=None, tabell=None, gruppe=None, bilde=False):
    """Bytene i en PPTX. `lysbilder` er [(tittel, [punkter])]. Tomme titler utelates.

    `notater` er {nr: tekst}, `tabell` er (nr, rader), `gruppe` er (nr, [tekster]),
    og `bilde` legger et bilde uten tekst på hvert lysbilde.
    """
    presentasjon = pptx.Presentation()
    for nr, (tittel, punkter) in enumerate(lysbilder, start=1):
        oppsett = presentasjon.slide_layouts[1 if punkter else 5]
        lysbilde = presentasjon.slides.add_slide(oppsett)
        if tittel and lysbilde.shapes.title is not None:
            lysbilde.shapes.title.text = tittel
        if punkter:
            ramme = lysbilde.placeholders[1].text_frame
            ramme.text = punkter[0]
            for punkt in punkter[1:]:
                ramme.add_paragraph().text = punkt
        if tabell and tabell[0] == nr:
            rader = tabell[1]
            form = lysbilde.shapes.add_table(
                len(rader), len(rader[0]), Inches(1), Inches(4), Inches(6), Inches(1)
            )
            for r, rad in enumerate(rader):
                for k, tekst in enumerate(rad):
                    form.table.cell(r, k).text = tekst
        if gruppe and gruppe[0] == nr:
            gruppeform = lysbilde.shapes.add_group_shape()
            for tekst in gruppe[1]:
                boks = gruppeform.shapes.add_textbox(
                    Inches(1), Inches(1), Inches(2), Inches(1)
                )
                boks.text_frame.text = tekst
        if bilde:
            lysbilde.shapes.add_picture(
                io.BytesIO(lag_bilde(50, 40)), Inches(1), Inches(1)
            )
        if notater and nr in notater:
            lysbilde.notes_slide.notes_text_frame.text = notater[nr]
    buffer = io.BytesIO()
    presentasjon.save(buffer)
    return buffer.getvalue()


def lag_bilde(bredde, hoyde, format="PNG", modus="RGB", farge=None, **lagre):
    """Bytene i et bilde med en enkel tegning, så JPEG og PNG ikke blir trivielle."""
    if farge is None:
        farge = (10, 120, 200, 128) if modus == "RGBA" else (10, 120, 200)
    bilde = Image.new(modus, (bredde, hoyde), farge)
    for x in range(0, bredde, max(1, bredde // 20)):
        for y in range(hoyde):
            bilde.putpixel((x, y), (0, 0, 0, 255) if modus == "RGBA" else (0, 0, 0))
    buffer = io.BytesIO()
    bilde.save(buffer, format=format, **lagre)
    return buffer.getvalue()


def stoy(bredde, hoyde, modus="RGB"):
    """Et PNG-bilde med støy, som komprimeres dårlig. Likt hver gang (fast frø)."""
    kanaler = len(modus)
    raa = random.Random(0).randbytes(bredde * hoyde * kanaler)
    bilde = Image.frombytes(modus, (bredde, hoyde), raa)
    buffer = io.BytesIO()
    bilde.save(buffer, format="PNG")
    return buffer.getvalue()
