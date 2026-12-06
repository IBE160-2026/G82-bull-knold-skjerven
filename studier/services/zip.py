"""Opplasting av flere notater i én ZIP-fil (FR-33).

Hver fil i ZIP-en går gjennom `valider_fil` og `last_opp`, akkurat som én
opplastet fil (AD-1). Notatene og jobbene lagres i én transaksjon: feiler noe,
lagres ingenting, og filene som alt er skrevet, slettes (AD-14). Det gjøres
ingen KI-kall her (AD-19). Quizene lages etterpå på fremdriftssiden, én jobb om
gangen, med de samme stegene som S8 (AD-9).

Utpakkingen er sikker: bare filnavnet brukes, mapper, skjulte filer og
`__MACOSX/` hoppes over uten melding, hver fil leses med en grense på 50 MB, og
ZIP-en avvises hvis den er over 500 MB utpakket (zip-bombe).
"""

import tempfile
import zipfile
from pathlib import PurePosixPath

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction

from farequiz import feilmeldinger
from studier.models import Zipopplasting
from studier.services.generering import opprett_jobb, sjekk_valg
from studier.services.notater import ENDELSER, MAKS_STORRELSE, last_opp, valider_fil
from studier.services.sletting import slett_filer

MAKS_ZIP = 500 * 1024 * 1024  # både ZIP-filen og summen utpakket
MAKS_FILER = 50  # filer som vurderes
MAKS_OPPFORINGER = 1000  # alle oppføringer i ZIP-en, også mapper og skjulte filer
ENDELSE = ".zip"
_UTF8_FLAGG = 0x800


def er_zip(navn):
    """Sann når filnavnet slutter på `.zip`, uansett store og små bokstaver og sti."""
    navn = PurePosixPath(str(navn or "").replace("\\", "/")).name
    return PurePosixPath(navn).suffix.lower() == ENDELSE


def _filnavn(info):
    """Stien i ZIP-en. Navn uten UTF-8-flagget leses som UTF-8, ellers som cp850 (Windows)."""
    navn = info.filename
    if not info.flag_bits & _UTF8_FLAGG:
        try:
            raa = navn.encode("cp437")
        except UnicodeError:
            pass
        else:
            try:
                navn = raa.decode("utf-8")
            except UnicodeError:
                navn = raa.decode("cp850")
    return navn.replace("\\", "/")


def _ignoreres(sti):
    """Mapper, skjulte filer og alt under `__MACOSX/` eller en skjult mappe."""
    # `..` og `.` i stien betyr ingenting, siden bare filnavnet brukes.
    deler = [del_ for del_ in sti.split("/") if del_ not in ("", ".", "..")]
    if not deler or sti.endswith("/"):
        return True
    return any(del_.startswith(".") or del_ == "__MACOSX" for del_ in deler)


def _les(arkiv, info):
    """Bytene i filen, høyst `MAKS_STORRELSE + 1`. `None` hvis filen ikke kan leses."""
    try:
        with arkiv.open(info) as fil:
            return fil.read(MAKS_STORRELSE + 1)
    except Exception:  # noqa: BLE001 CRC, kryptering og feil fra zlib, bz2, lzma og zstd.
        return None


def _filer(arkiv):
    """Filene som skal vurderes, som (info, filnavn). Hever `ValidationError` over grensene."""
    oppforinger = arkiv.infolist()
    if len(oppforinger) > MAKS_OPPFORINGER:
        raise ValidationError(feilmeldinger.ZIP_FOR_MANGE_OPPFORINGER, code="for_mange")
    filer = []
    for info in oppforinger:
        sti = _filnavn(info)
        if info.is_dir() or _ignoreres(sti):
            continue
        filer.append((info, PurePosixPath(sti).name))
    if len(filer) > MAKS_FILER:
        raise ValidationError(feilmeldinger.ZIP_FOR_MANGE, code="for_mange")
    # Størrelsen som står i ZIP-en. Den faktiske telles også når filene leses.
    if sum(info.file_size for info, _ in filer) > MAKS_ZIP:
        raise ValidationError(feilmeldinger.ZIP_FOR_STOR, code="for_stor")
    return filer


def _hopp_over(overhoppet, navn, grunn):
    overhoppet.append({"navn": navn, "grunn": feilmeldinger.ZIP_HOPPET_OVER[grunn]})


def _grunn(navn, feil):
    """Grunnen til at `valider_fil` avviste filen: format, for_stor, tom eller ulesbar."""
    if PurePosixPath(navn).suffix.lower() not in ENDELSER:
        return "format"
    if feil.code in ("for_stor", "tom"):
        return feil.code
    # Riktig endelse, men innholdet kan ikke tolkes (ødelagt PDF, DOCX, TXT, PPTX
    # eller bilde).
    return "ulesbar"


def _pakk_ut(arkiv):
    """Leser og sjekker alle filene, utenfor transaksjonen. Gir (gyldige, overhoppet).

    `gyldige` er midlertidige filer som `UploadedFile`. Kalleren lukker dem.
    """
    gyldige = []
    overhoppet = []
    utpakket = 0
    try:
        for info, navn in _filer(arkiv):
            # Også ZIP i ZIP, som ikke pakkes ut.
            if PurePosixPath(navn).suffix.lower() not in ENDELSER:
                _hopp_over(overhoppet, navn, "format")
                continue
            if info.file_size > MAKS_STORRELSE:
                _hopp_over(overhoppet, navn, "for_stor")
                continue
            data = _les(arkiv, info)
            if data is None:
                _hopp_over(overhoppet, navn, "ulesbar")
                continue
            utpakket += len(data)
            if utpakket > MAKS_ZIP:
                raise ValidationError(feilmeldinger.ZIP_FOR_STOR, code="for_stor")
            # Lukkes av kalleren (eller under), ikke i en with-blokk.
            midlertidig = tempfile.TemporaryFile()  # noqa: SIM115
            midlertidig.write(data)
            fil = UploadedFile(midlertidig, name=navn, size=len(data))
            del data
            try:
                valider_fil(fil)
            except ValidationError as feil:
                fil.close()
                _hopp_over(overhoppet, navn, _grunn(navn, feil))
                continue
            gyldige.append(fil)
    except BaseException:
        for fil in gyldige:
            fil.close()
        raise
    return gyldige, overhoppet


def last_opp_zip(emne, opplastet_fil, bruker, vanskelighetsgrad, antall):
    """Lagrer hver gyldig fil i ZIP-en som et notat i `emne`, med én ventende jobb per notat.

    Gir `Zipopplasting`. Hever `PermissionDenied` uten godtatte vilkår (AD-23),
    `ValueError` ved ugyldig nivå eller antall, `Http404` hvis emnet ikke er
    brukerens, og `ValidationError` når ZIP-en ikke kan åpnes, er over
    grensene eller ikke har noen gyldige filer. Da lagres ingenting.

    Utpakkingen og sjekken skjer før transaksjonen, så skrivelåsen i SQLite
    bare holdes mens filene lagres og radene lages (AD-19).
    """
    if not getattr(bruker, "vilkar_godtatt", None):
        raise PermissionDenied("Vilkårene er ikke godtatt.")
    sjekk_valg(vanskelighetsgrad, antall)
    if not opplastet_fil:
        raise ValidationError(feilmeldinger.VELG_FIL, code="required")
    if opplastet_fil.size > MAKS_ZIP:
        raise ValidationError(feilmeldinger.ZIP_FOR_STOR, code="for_stor")

    try:
        opplastet_fil.seek(0)
        arkiv = zipfile.ZipFile(opplastet_fil)
    except Exception:  # noqa: BLE001 En ødelagt ZIP gir mange ulike feil.
        raise ValidationError(feilmeldinger.ZIP_ODELAGT, code="odelagt") from None
    with arkiv:
        gyldige, overhoppet = _pakk_ut(arkiv)

    lagret = []
    try:
        if not gyldige:
            raise ValidationError(feilmeldinger.ZIP_INGEN_GYLDIGE, code="ingen_gyldige")
        with transaction.atomic():
            notater = []
            for fil in gyldige:
                notat = last_opp(emne, fil, bruker)
                lagret.append(notat.fil.name)
                notater.append(notat)
            opplasting = Zipopplasting.objects.create(
                emne_id=emne.pk,
                vanskelighetsgrad=vanskelighetsgrad,
                antall=antall,
                overhoppet=overhoppet,
            )
            for notat in notater:
                opprett_jobb(notat, vanskelighetsgrad, antall, zipopplasting=opplasting)
    except BaseException:
        slett_filer(lagret)
        raise
    finally:
        for fil in gyldige:
            fil.close()
    return opplasting
