"""Tester for notater som PPTX og bilder (spec-pptx-og-bilder), én per rad i I/O-matrisen.

Opplasting, `valider_fil` for ekte og falskt innhold, ZIP og testmodus med quiz
og sammendrag. Testfilene lages i koden. API-et kalles aldri (AD-12).
"""

import socket
from unittest import mock

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

import ki
from farequiz import feilmeldinger
from ki import generering as ki_generering
from ki import oppsummering
from ki.filfabrikk import lag_bilde, lag_pptx
from studier.models import Feilkode, Filtype, Notat, Zipopplasting
from studier.services.generering import generer_synkront
from studier.services.notater import valider_fil
from studier.services.sammendrag import lag_synkront
from studier.tests.test_last_opp import OpplastingTestCase, _docx
from studier.tests.test_zip import ZipTestCase

PPTX = lag_pptx(
    [
        ("HTML", ["Elementer beskriver innholdet.", "Attributter gir mer info."]),
        ("Tabell", []),
    ],
    notater={1: "Husk alt-tekst på bilder."},
    tabell=(2, [["Element", "Bruk"], ["nav", "Navigasjon"]]),
)


class ValiderFilTest(OpplastingTestCase):
    def test_ekte_innhold_gir_filtype(self):
        tilfeller = {
            "forelesning.pptx": (PPTX, Filtype.PPTX),
            "tavle.jpg": (lag_bilde(40, 30, format="JPEG"), Filtype.JPG),
            "tavle.JPEG": (lag_bilde(40, 30, format="JPEG"), Filtype.JPG),
            "skisse.png": (lag_bilde(40, 30), Filtype.PNG),
            # PPTX uten tekst godtas her og gir «for lite innhold» ved generering.
            "bilder.pptx": (lag_pptx([("", [])], bilde=True), Filtype.PPTX),
        }
        for navn, (raa, filtype) in tilfeller.items():
            with self.subTest(navn=navn):
                self.assertEqual(valider_fil(SimpleUploadedFile(navn, raa)), filtype)

    def test_falskt_innhold_gir_format(self):
        hel = lag_bilde(400, 300, format="JPEG")
        tilfeller = {
            "notat.png": b"Dette er bare tekst.",
            "avkuttet.jpg": hel[: len(hel) // 2],
            "gif.png": lag_bilde(10, 10, format="GIF"),
            "lysbilder.pptx": _docx("Dette er en DOCX."),
            "tilfeldig.pptx": b"PK\x03\x04 tilfeldige bytes",
            "pdf.pptx": b"%PDF-1.4\n" + b"x" * 100,
        }
        for navn, raa in tilfeller.items():
            with self.subTest(navn=navn):
                with self.assertRaises(ValidationError) as fanget:
                    valider_fil(SimpleUploadedFile(navn, raa))
                self.assertEqual(fanget.exception.code, "format")


class OpplastingTest(OpplastingTestCase):
    def test_pptx_gir_notat(self):
        svar = self._send("forelesning.pptx", PPTX)
        notat = Notat.objects.get()
        self.assertRedirects(svar, f"/notater/{notat.pk}/")
        self.assertEqual(
            (notat.navn, notat.originalnavn, notat.filtype),
            ("forelesning", "forelesning.pptx", "pptx"),
        )
        self.assertTrue(notat.fil.name.endswith(".pptx"))
        self.assertEqual(len(self._filer()), 1)

    def test_bilder_gir_notat(self):
        for navn, raa, filtype in (
            ("tavle.jpg", lag_bilde(400, 300, format="JPEG"), "jpg"),
            ("mobil.jpeg", lag_bilde(400, 300, format="JPEG"), "jpg"),
            ("skisse.png", lag_bilde(400, 300, modus="RGBA"), "png"),
        ):
            with self.subTest(navn=navn):
                self._send(navn, raa)
                notat = Notat.objects.latest("pk")
                self.assertEqual(notat.filtype, filtype)
                self.assertEqual(notat.navn, navn.rsplit(".", 1)[0])
                self.assertTrue(notat.fil.name.endswith(f".{filtype}"))

    def test_falskt_bilde_odelagt_bilde_falsk_pptx_og_ppt_avvises(self):
        hel = lag_bilde(400, 300, format="JPEG")
        for navn, raa in (
            ("notat.png", b"Dette er bare tekst."),
            ("tavle.jpg", hel[: len(hel) // 2]),
            ("lysbilder.pptx", _docx("En DOCX.")),
            ("lysbilder.pptx", b"tilfeldige bytes"),
            ("gammel.ppt", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 100),
        ):
            with self.subTest(navn=navn):
                self._sjekk_avvist(self._send(navn, raa), feilmeldinger.FIL_FEIL_FORMAT)
        self.assertEqual(Notat.objects.count(), 0)
        self.assertEqual(self._filer(), [])

    def test_for_stor_har_egen_tekst_for_bilder(self):
        for filtype in ("jpg", "png"):
            with self.subTest(filtype=filtype):
                for funksjon in (
                    feilmeldinger.generering_feilet,
                    feilmeldinger.sammendrag_feilet,
                ):
                    self.assertEqual(
                        funksjon("for_stor", filtype), feilmeldinger.BILDE_FOR_STOR
                    )
        self.assertEqual(
            feilmeldinger.generering_feilet("for_stor", "pptx"),
            feilmeldinger.GENERERING_FEIL["for_stor"],
        )
        self.assertEqual(
            feilmeldinger.generering_feilet("timeout", "jpg"),
            feilmeldinger.GENERERING_FEIL["timeout"],
        )

    def test_feilmeldingen_lister_de_nye_formatene(self):
        self.assertEqual(
            feilmeldinger.FIL_FEIL_FORMAT,
            "Formatet støttes ikke. Bruk PDF, DOCX, TXT, PPTX, JPG eller PNG.",
        )


class TestmodusTest(OpplastingTestCase):
    """Quiz og sammendrag for de nye typene uten API-kall (AD-12)."""

    def setUp(self):
        super().setUp()
        klient = mock.patch.object(ki_generering, "_klient")
        self.klient = klient.start()
        self.addCleanup(klient.stop)
        nett = mock.patch.object(
            socket.socket, "connect", side_effect=AssertionError("nettverkskall")
        )
        nett.start()
        self.addCleanup(nett.stop)

    def _notat(self, navn, raa):
        self._send(navn, raa)
        return Notat.objects.latest("pk")

    def test_pptx_og_bilde_gir_quiz_og_sammendrag(self):
        pptx_notat = self._notat("forelesning.pptx", PPTX)
        bilde_notat = self._notat("tavle.jpg", lag_bilde(2000, 1500, format="JPEG"))

        for notat in (pptx_notat, bilde_notat):
            with self.subTest(filtype=notat.filtype):
                quiz = generer_synkront(notat, "middels", 5)
                self.assertIs(quiz.forhandslagret, True)
                self.assertEqual(quiz.sporsmal.count(), 5)

        sammendrag = lag_synkront(pptx_notat)
        self.assertIs(sammendrag.testmodus, True)
        self.assertIn("Elementer beskriver innholdet.", sammendrag.tekst)

        sammendrag = lag_synkront(bilde_notat)
        self.assertIs(sammendrag.testmodus, True)
        self.assertEqual(sammendrag.tekst, oppsummering.TESTMODUS_BILDE)
        self.klient.assert_not_called()

    def test_pptx_uten_tekst_gir_for_lite_innhold(self):
        notat = self._notat("bilder.pptx", lag_pptx([("", []), ("", [])], bilde=True))
        with self.assertRaises(ki.KIFeil) as fanget:
            generer_synkront(notat, "middels", 5)
        self.assertEqual(fanget.exception.kode, Feilkode.FOR_LITE_INNHOLD)
        with self.assertRaises(ki.KIFeil) as fanget:
            lag_synkront(notat)
        self.assertEqual(fanget.exception.kode, Feilkode.FOR_LITE_INNHOLD)
        self.klient.assert_not_called()


class ZipMedNyeTyperTest(ZipTestCase):
    def test_pptx_og_png_blir_notater_og_ppt_hoppes_over(self):
        self._send(
            {
                "a.pptx": PPTX,
                "uke1/b.png": lag_bilde(400, 300),
                "c.ppt": b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 100,
                "d.jpg": b"ikke et bilde",
            }
        )
        opplasting = Zipopplasting.objects.get()
        notater = list(Notat.objects.order_by("pk"))
        self.assertEqual(
            [(n.navn, n.filtype) for n in notater], [("a", "pptx"), ("b", "png")]
        )
        self.assertEqual(
            opplasting.overhoppet,
            [
                {"navn": "c.ppt", "grunn": "formatet støttes ikke"},
                {"navn": "d.jpg", "grunn": "filen kan ikke leses"},
            ],
        )
        # Én quiz per notat på fremdriftssiden, i testmodus.
        self._kjor_alle(opplasting)
        for notat in notater:
            with self.subTest(notat=notat.navn):
                self.assertEqual(notat.quizer.count(), 1)
