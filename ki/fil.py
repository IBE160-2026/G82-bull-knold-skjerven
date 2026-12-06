"""Leser en notatfil (FR-9). PDF sendes hel. Fra DOCX og TXT hentes teksten.

En PDF over `GRENSE_PDF_HEL` (20 MB) er for stor til å sendes hel. Da hentes
teksten ut med pypdf og sendes som tekst, som for DOCX og TXT. Skannede sider
og bilder går da tapt, og en PDF uten tekst gir `for_lite_innhold` (FR-9).
"""

import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

import docx
import pypdf

from .feil import KIFeil

TYPER = {".pdf": "pdf", ".docx": "docx", ".txt": "txt"}
# Base64 gjør fila en tredjedel større, og API-et tar 32 MB per forespørsel.
GRENSE_PDF_HEL = 20 * 1024 * 1024


@dataclass(frozen=True)
class Innhold:
    """`sha256` er hex-digest av filens bytes.

    `data` er bytes for en PDF som sendes hel, og tekst ellers, også for en
    PDF over `GRENSE_PDF_HEL`.
    """

    sha256: str
    type: str
    data: bytes | str


def les_fil(sti):
    """Leser filen på `sti` og gir `Innhold`. Hever `KIFeil` hvis filen ikke kan brukes."""
    sti = Path(sti)
    filtype = TYPER.get(sti.suffix.lower())
    if filtype is None:
        raise KIFeil("api_feil", "filtypen støttes ikke")
    try:
        raa = sti.read_bytes()
    except OSError as feil:
        raise KIFeil("api_feil", "filen kunne ikke leses") from feil

    sha256 = hashlib.sha256(raa).hexdigest()
    if filtype == "pdf" and len(raa) <= GRENSE_PDF_HEL:
        return Innhold(sha256, filtype, raa)

    # Teksten hentes fra de samme bytene som hashen, ikke fra en ny lesing av filen.
    if filtype == "pdf":
        tekst = _pdf_tekst(raa)
    elif filtype == "docx":
        tekst = _docx_tekst(raa)
    else:
        tekst = _txt_tekst(raa)
    if not tekst.strip():
        raise KIFeil("for_lite_innhold", "filen har ingen tekst")
    return Innhold(sha256, filtype, tekst)


def _pdf_tekst(raa):
    try:
        leser = pypdf.PdfReader(io.BytesIO(raa))
        sider = [side.extract_text() or "" for side in leser.pages]
    except Exception as feil:
        # pypdf kan feile på mange måter med en ødelagt eller kryptert fil. Et nytt
        # forsøk hjelper ikke, og PDF-en er for stor til å sendes hel (AD-10).
        raise KIFeil("for_stor", "stor PDF-fil kunne ikke leses") from feil
    return "\n\n".join(sider)


def _docx_tekst(raa):
    try:
        dokument = docx.Document(io.BytesIO(raa))
    except Exception as feil:
        # python-docx kan feile på mange måter med en ødelagt fil (zip, XML, deler).
        raise KIFeil("api_feil", "DOCX-filen kunne ikke åpnes") from feil
    return "\n".join(avsnitt.text for avsnitt in dokument.paragraphs)


def _txt_tekst(raa):
    try:
        return raa.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raa.decode("cp1252", errors="replace")
