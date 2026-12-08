"""Leser en notatfil (FR-9). PDF sendes hel, et bilde sendes som bilde, og fra
DOCX, TXT og PPTX hentes teksten.

En PDF over `GRENSE_PDF_HEL` (20 MB) er for stor til å sendes hel. Da hentes
teksten ut med pypdf og sendes som tekst, som for DOCX og TXT. Skannede sider
og bilder går da tapt, og en PDF uten tekst gir `for_lite_innhold` (FR-9).

Fra en DOCX hentes avsnitt og tabeller i rekkefølgen de står i dokumentet,
med én linje per tabellrad. Topptekst og bunntekst kommer ikke med.

Fra en PPTX hentes tittel, tekstbokser, tabeller og notater for
foredragsholderen, lysbilde for lysbilde. Bilder i lysbildene sendes ikke.
Et bilde (JPG eller PNG) skaleres ned til høyst `MAKS_KANT` px på lengste side
og kodes på nytt, så det holder seg godt under grensene i API-et.
"""

import hashlib
import io
import math
import zipfile
from dataclasses import dataclass
from pathlib import Path

import docx
import pptx
import pypdf
from docx.table import Table
from PIL import Image, ImageOps
from pptx.shapes.group import GroupShape

from .feil import KIFeil

TYPER = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".txt": "txt",
    ".pptx": "pptx",
    ".jpg": "jpg",
    ".jpeg": "jpg",
    ".png": "png",
}
BILDETYPER = frozenset({"jpg", "png"})
# Base64 gjør fila en tredjedel større, og API-et tar 32 MB per forespørsel.
GRENSE_PDF_HEL = 20 * 1024 * 1024

# Bilder. Lengre kanter skaleres ned uansett i API-et, så større bilder gir bare
# en tyngre forespørsel. Den kodete fila holdes under `MAKS_BILDE`, så base64
# blir høyst 4 MB, godt under API-grensen på 5 MB per bilde.
MAKS_KANT = 1568
MAKS_BILDE = 3 * 1024 * 1024
JPEG_KVALITET = 85
# Flere piksler avvises før bildet dekodes (bildebombe). Pillow advarer over
# omtrent 89 millioner, og et 48 MP mobilbilde er godt under.
MAKS_PIKSLER = 80_000_000
# MPO er JPEG fra mobilkameraer med flere bilder i fila. Bare det første brukes.
_BILDEFORMATER = frozenset({"JPEG", "PNG", "MPO"})
# En PPTX avvises over så mye utpakket (zip-bombe), som grensen for en ZIP (FR-33).
MAKS_PPTX_UTPAKKET = 500 * 1024 * 1024


@dataclass(frozen=True)
class Innhold:
    """`sha256` er hex-digest av filens bytes.

    `data` er bytes for en PDF som sendes hel og for et bilde, og tekst ellers,
    også for en PDF over `GRENSE_PDF_HEL`. `media_type` er satt for et bilde
    (`image/jpeg` eller `image/png`, etter at bildet er kodet på nytt).
    """

    sha256: str
    type: str
    data: bytes | str
    media_type: str = ""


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
    if filtype in BILDETYPER:
        data, media_type = _bilde(raa)
        return Innhold(sha256, filtype, data, media_type)

    # Teksten hentes fra de samme bytene som hashen, ikke fra en ny lesing av filen.
    if filtype == "pdf":
        tekst = _pdf_tekst(raa)
    elif filtype == "docx":
        tekst = _docx_tekst(raa)
    elif filtype == "pptx":
        tekst = _pptx_tekst(raa)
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
    return "\n".join(_docx_linjer(dokument))


def _docx_linjer(beholder):
    """Avsnitt og tabeller i rekkefølgen de står i dokumentet eller cellen.

    En tabell blir én linje per rad med ` | ` mellom cellene, som i en PPTX.
    Topptekst, bunntekst og fotnoter kommer ikke med.
    """
    for blokk in beholder.iter_inner_content():
        if isinstance(blokk, Table):
            yield from _docx_tabell(blokk)
        else:
            yield blokk.text


def _docx_tabell(tabell):
    """Radene i tabellen. En tabell python-docx ikke klarer å lese, hoppes over,
    så resten av dokumentet blir med."""
    try:
        rader = []
        for rad in tabell.rows:
            celler = []
            forrige = None
            for celle in rad.cells:
                # En celle som er slått sammen over flere kolonner, gjentas i `rad.cells`.
                if celle._tc is forrige:
                    continue
                forrige = celle._tc
                celler.append(" ".join(" ".join(_docx_linjer(celle)).split()))
            if any(celler):
                rader.append(" | ".join(celler))
    except NotImplementedError, AttributeError, IndexError, KeyError, ValueError:
        return []
    return rader


def _txt_tekst(raa):
    try:
        return raa.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raa.decode("cp1252", errors="replace")


# PPTX


def pptx_ok(raa):
    """Sann når `raa` er en PPTX som kan leses helt. Teksten kan være tom."""
    try:
        _pptx_tekst(raa)
    except KIFeil:
        return False
    return True


def _pptx_tekst(raa):
    """Teksten lysbilde for lysbilde, med «Lysbilde N» over. Tom tekst uten innhold.

    Et lysbilde uten tekst får ingen overskrift, så en PPTX med bare bilder gir
    tom tekst og dermed `for_lite_innhold`. Hever `KIFeil("format")` for en fil
    som ikke kan leses. Et nytt forsøk hjelper ikke.
    """
    try:
        with zipfile.ZipFile(io.BytesIO(raa)) as arkiv:
            oppforinger = arkiv.infolist()
        navn = {info.filename for info in oppforinger}
        if "ppt/presentation.xml" not in navn:
            raise ValueError("mangler ppt/presentation.xml")
        if sum(info.file_size for info in oppforinger) > MAKS_PPTX_UTPAKKET:
            raise ValueError("for stor utpakket")
        presentasjon = pptx.Presentation(io.BytesIO(raa))
        deler = []
        for nr, lysbilde in enumerate(presentasjon.slides, start=1):
            linjer = _lysbilde_linjer(lysbilde)
            if linjer:
                deler.append("\n".join([f"Lysbilde {nr}", *linjer]))
    except Exception as feil:
        # python-pptx kan feile på mange måter med en ødelagt fil (zip, XML, deler).
        raise KIFeil("format", "PPTX-filen kunne ikke leses") from feil
    return "\n\n".join(deler)


def _lysbilde_linjer(lysbilde):
    linjer = []
    tittel = lysbilde.shapes.title
    if tittel is not None:
        linjer += _figur_linjer(tittel)
    for figur in lysbilde.shapes:
        if tittel is not None and figur.shape_id == tittel.shape_id:
            continue
        linjer += _figur_linjer(figur)
    if lysbilde.has_notes_slide:
        notater = _tekstramme(lysbilde.notes_slide.notes_text_frame)
        if notater:
            linjer += ["Notater:", *notater]
    return linjer


def _figur_linjer(figur):
    """Tekst fra en tekstboks, en tabell eller en gruppe (rekursivt).

    Bilder, diagrammer og SmartArt hoppes over. En figur python-pptx ikke kan
    lese, hoppes også over, så resten av lysbildet blir med.
    """
    try:
        if isinstance(figur, GroupShape):
            return [linje for under in figur.shapes for linje in _figur_linjer(under)]
        if getattr(figur, "has_table", False):
            rader = []
            for rad in figur.table.rows:
                celler = [" ".join(celle.text.split()) for celle in rad.cells]
                if any(celler):
                    rader.append(" | ".join(celler))
            return rader
        if getattr(figur, "has_text_frame", False):
            return _tekstramme(figur.text_frame)
    except NotImplementedError, AttributeError, KeyError, ValueError:
        return []
    return []


def _tekstramme(ramme):
    if ramme is None:
        return []
    return [a.text.strip() for a in ramme.paragraphs if a.text.strip()]


# Bilder


def _dekod(raa):
    """Åpner og dekoder bildet én gang. Gir et lastet `Image`, eller hever `ValueError`.

    Bare JPEG, MPO (første bilde) og PNG, med høyst `MAKS_PIKSLER` piksler,
    sjekket før dekoding. En JPEG dekodes i redusert størrelse med `draft`, men
    aldri mindre enn det som trengs for `MAKS_KANT`.
    """
    bilde = Image.open(io.BytesIO(raa))
    if bilde.format not in _BILDEFORMATER:
        raise ValueError("formatet støttes ikke")
    bredde, hoyde = bilde.size
    if bredde * hoyde > MAKS_PIKSLER:
        raise ValueError("for mange piksler")
    if bilde.format in ("JPEG", "MPO"):
        faktor = max(bredde, hoyde) / MAKS_KANT
        if faktor > 1:
            bilde.draft(None, (math.ceil(bredde / faktor), math.ceil(hoyde / faktor)))
    bilde.load()
    return bilde


def bilde_ok(raa):
    """Sann når `raa` er et JPEG- eller PNG-bilde som kan dekodes, og ikke har for mange piksler."""
    try:
        _dekod(raa)
    except Exception:  # noqa: BLE001 Pillow gir mange ulike feil for ødelagte bilder.
        return False
    return True


def _bilde(raa):
    """Bildet skalert ned og kodet på nytt. Gir (bytes, media_type).

    JPEG med kvalitet `JPEG_KVALITET`, eller PNG når bildet har gjennomsiktighet.
    Er resultatet over `MAKS_BILDE`, skaleres det ned igjen til det holder, men
    ikke under 200 px. Da gir det `for_stor`. Et bilde som ikke kan leses, gir
    `format`, fordi et nytt forsøk ikke hjelper.
    """
    try:
        apnet = _dekod(raa)
        # Mobilbilder er ofte lagret liggende med en EXIF-merknad om å snu dem.
        bilde = ImageOps.exif_transpose(apnet)
        bilde, gjennomsiktig = _til_rgb_eller_rgba(bilde)
        kant = MAKS_KANT
        while True:
            kopi = bilde.copy()
            kopi.thumbnail((kant, kant), Image.Resampling.LANCZOS)
            data = _kod(kopi, gjennomsiktig)
            if len(data) <= MAKS_BILDE or kant <= 200:
                break
            kant = int(kant * 0.75)
    except Exception as feil:  # Pillow gir mange ulike feil for ødelagte bilder.
        raise KIFeil("format", "bildet kunne ikke leses") from feil
    if len(data) > MAKS_BILDE:
        raise KIFeil("for_stor", "bildet er for stort etter nedskalering")
    return data, "image/png" if gjennomsiktig else "image/jpeg"


def _til_rgb_eller_rgba(bilde):
    """Gir (bilde, gjennomsiktig). RGBA bare når minst én piksel faktisk er gjennomsiktig.

    Et skjermbilde i PNG har ofte en alfakanal som er helt dekkende. Det sendes
    som JPEG. En fargenøkkel (`transparency`, tRNS i PNG) regnes som alfa.
    16-bits gråtoner skaleres til 8 bit først, ellers blir de nesten hvite.
    """
    if bilde.mode.startswith("I;16") or bilde.mode == "I":
        bilde = bilde.convert("I").point(lambda v: v * (1 / 257)).convert("L")
    har_alfa = bilde.mode in ("RGBA", "LA", "PA", "RGBa", "La") or (
        "transparency" in bilde.info
    )
    if har_alfa:
        rgba = bilde.convert("RGBA")
        if rgba.getchannel("A").getextrema()[0] < 255:
            return rgba, True
    return bilde.convert("RGB"), False


def _kod(bilde, gjennomsiktig):
    ut = io.BytesIO()
    if gjennomsiktig:
        bilde.save(ut, format="PNG", optimize=True)
    else:
        bilde.save(ut, format="JPEG", quality=JPEG_KVALITET, optimize=True)
    return ut.getvalue()
