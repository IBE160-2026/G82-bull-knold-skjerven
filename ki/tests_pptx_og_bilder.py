"""Tester for PPTX og bilder i `ki` (spec-pptx-og-bilder).

`les_fil` for PPTX (tekst, tabeller, grupper og notater) og bilder (nedskalering,
gjennomsiktighet, EXIF og ødelagte bilder), blokkene som sendes i `generer` og
`oppsummer`, og testmodus. Testfilene lages i koden. API-et kalles aldri.
"""

import base64
import hashlib
import io
import json
import socket
import tempfile
from pathlib import Path
from unittest import mock

from django.test import SimpleTestCase, override_settings
from PIL import Image

import ki
from ki import (
    Innhold,
    KIFeil,
    bilde_ok,
    fil,
    generer,
    generering,
    les_fil,
    oppsummer,
    oppsummering,
)
from ki.filfabrikk import lag_bilde, lag_pptx, stoy
from ki.tests_generering import FalskKlient, lag_quiz, modellsvar


class FilTestCase(SimpleTestCase):
    def setUp(self):
        mappe = tempfile.TemporaryDirectory()
        self.addCleanup(mappe.cleanup)
        self.mappe = Path(mappe.name)

    def skriv(self, navn, raa):
        sti = self.mappe / navn
        sti.write_bytes(raa)
        return sti

    def assertKIFeil(self, kode, sti):
        with self.assertRaises(KIFeil) as fanget:
            les_fil(sti)
        self.assertEqual(fanget.exception.kode, kode)


class PptxTest(FilTestCase):
    def test_titler_punkter_tabell_og_notater_per_lysbilde(self):
        raa = lag_pptx(
            [
                ("HTML", ["Elementer", "Attributter"]),
                ("CSS", ["Selektorer"]),
                ("Oppsummering", []),
            ],
            notater={2: "Husk spesifisitet.\nOg arv."},
            tabell=(3, [["Begrep", "Betydning"], ["div", "blokk"]]),
        )
        innhold = les_fil(self.skriv("forelesning.pptx", raa))
        self.assertEqual(innhold.type, "pptx")
        self.assertIsInstance(innhold.data, str)
        self.assertEqual(innhold.media_type, "")
        self.assertEqual(innhold.sha256, hashlib.sha256(raa).hexdigest())
        self.assertEqual(
            innhold.data,
            "Lysbilde 1\nHTML\nElementer\nAttributter\n\n"
            "Lysbilde 2\nCSS\nSelektorer\nNotater:\nHusk spesifisitet.\nOg arv.\n\n"
            "Lysbilde 3\nOppsummering\nBegrep | Betydning\ndiv | blokk",
        )

    def test_tekst_i_grupper_tas_med(self):
        raa = lag_pptx([("Gruppe", [])], gruppe=(1, ["Inne i gruppa", "Og her"]))
        innhold = les_fil(self.skriv("g.pptx", raa))
        self.assertIn("Inne i gruppa\nOg her", innhold.data)

    def test_lysbilde_uten_tekst_far_ingen_overskrift_men_nummeret_folger_lysbildet(
        self,
    ):
        raa = lag_pptx([("Første", []), ("", []), ("Tredje", [])])
        innhold = les_fil(self.skriv("hull.pptx", raa))
        self.assertEqual(innhold.data, "Lysbilde 1\nFørste\n\nLysbilde 3\nTredje")

    def test_bilder_i_lysbildene_sendes_ikke_og_uten_tekst_gir_for_lite_innhold(self):
        raa = lag_pptx([("", []), ("", [])], bilde=True)
        self.assertKIFeil("for_lite_innhold", self.skriv("bilder.pptx", raa))

    def test_odelagt_pptx_gir_format(self):
        # Et nytt forsøk hjelper ikke, så ikke `api_feil` («KI-tjenesten svarte ikke»).
        self.assertKIFeil("format", self.skriv("odelagt.pptx", b"PK ikke en pptx"))

    def test_figur_som_ikke_kan_leses_hoppes_over(self):
        raa = lag_pptx([("HTML", ["Elementer."])], gruppe=(1, ["I gruppa"]))

        with mock.patch.object(
            fil.GroupShape,
            "shapes",
            new_callable=mock.PropertyMock,
            side_effect=NotImplementedError,
        ):
            innhold = les_fil(self.skriv("rar.pptx", raa))
        self.assertEqual(innhold.data, "Lysbilde 1\nHTML\nElementer.")

    def test_pptx_ok(self):
        self.assertTrue(fil.pptx_ok(lag_pptx([("HTML", [])])))
        # Uten tekst er fortsatt en gyldig PPTX.
        self.assertTrue(fil.pptx_ok(lag_pptx([("", [])], bilde=True)))
        for raa in (b"", b"PK ikke en pptx", lag_bilde(10, 10)):
            with self.subTest(raa=raa[:8]):
                self.assertFalse(fil.pptx_ok(raa))

    def test_pptx_over_grensen_utpakket_avvises(self):
        raa = lag_pptx([("HTML", ["Elementer."])])
        with mock.patch.object(fil, "MAKS_PPTX_UTPAKKET", 1000):
            self.assertFalse(fil.pptx_ok(raa))
            self.assertKIFeil("format", self.skriv("bombe.pptx", raa))

    def test_feil_ved_lesing_av_lysbildene_avvises(self):
        raa = lag_pptx([("HTML", ["Elementer."])])
        with mock.patch.object(fil, "_lysbilde_linjer", side_effect=KeyError("rId9")):
            self.assertFalse(fil.pptx_ok(raa))


class BildeTest(FilTestCase):
    def test_stort_jpg_skaleres_ned_til_1568_og_sendes_som_jpeg(self):
        raa = lag_bilde(4000, 3000, format="JPEG")
        innhold = les_fil(self.skriv("tavle.jpg", raa))
        self.assertEqual(innhold.type, "jpg")
        self.assertEqual(innhold.media_type, "image/jpeg")
        self.assertIsInstance(innhold.data, bytes)
        # Hashen er av originalfila, så mock-oppslaget i testmodus er stabilt.
        self.assertEqual(innhold.sha256, hashlib.sha256(raa).hexdigest())
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.format, "JPEG")
            self.assertEqual(bilde.size, (1568, 1176))
        self.assertLessEqual(len(innhold.data), fil.MAKS_BILDE)
        # Under API-grensen på 5 MB per bilde, også som base64.
        self.assertLess(len(base64.standard_b64encode(innhold.data)), 5 * 1024 * 1024)

    def test_stor_jpeg_dekodes_i_redusert_storrelse(self):
        bilde = fil._dekod(lag_bilde(4000, 3000, format="JPEG"))
        self.assertEqual(bilde.size, (2000, 1500))

    def test_mpo_fra_mobilkamera_brukes_som_jpeg_med_forste_bilde(self):
        forste = Image.new("RGB", (400, 300), (200, 10, 10))
        andre = Image.new("RGB", (400, 300), (10, 10, 200))
        buffer = io.BytesIO()
        forste.save(buffer, format="MPO", save_all=True, append_images=[andre])
        raa = buffer.getvalue()
        with Image.open(io.BytesIO(raa)) as apnet:
            self.assertEqual(apnet.format, "MPO")
        self.assertTrue(bilde_ok(raa))
        innhold = les_fil(self.skriv("kamera.jpg", raa))
        self.assertEqual(innhold.media_type, "image/jpeg")
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            rod, _, bla = bilde.convert("RGB").getpixel((200, 150))
            self.assertGreater(rod, bla)

    def test_16_bit_graatoner_blir_ikke_hvite(self):
        bilde = Image.new("I;16", (100, 100), 0x4000)
        buffer = io.BytesIO()
        bilde.save(buffer, format="PNG")
        innhold = les_fil(self.skriv("gra16.png", buffer.getvalue()))
        self.assertEqual(innhold.media_type, "image/jpeg")
        with Image.open(io.BytesIO(innhold.data)) as ut:
            verdi = ut.convert("L").getpixel((50, 50))
        # 0x4000 av 0xFFFF er omtrent 64 av 255.
        self.assertTrue(55 <= verdi <= 75, verdi)

    def test_cmyk_jpeg_blir_rgb_jpeg(self):
        raa = lag_bilde(200, 100, format="JPEG", modus="CMYK", farge=(0, 255, 255, 0))
        innhold = les_fil(self.skriv("trykk.jpg", raa))
        self.assertEqual(innhold.media_type, "image/jpeg")
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.mode, "RGB")
            rod, gronn, _ = bilde.getpixel((1, 50))
            self.assertGreater(rod, gronn)

    def test_la_med_gjennomsiktighet_blir_png(self):
        bilde = Image.new("LA", (100, 100), (100, 128))
        buffer = io.BytesIO()
        bilde.save(buffer, format="PNG")
        raa = buffer.getvalue()
        innhold = les_fil(self.skriv("la.png", raa))
        self.assertEqual(innhold.media_type, "image/png")

    def test_fargenokkel_trns_regnes_som_gjennomsiktighet(self):
        for modus, farge, nokkel in (
            ("RGB", (255, 255, 255), (255, 255, 255)),
            ("L", 255, 255),
        ):
            with self.subTest(modus=modus):
                bilde = Image.new(modus, (50, 50), farge)
                bilde.putpixel((5, 5), (0, 0, 0) if modus == "RGB" else 0)
                buffer = io.BytesIO()
                bilde.save(buffer, format="PNG", transparency=nokkel)
                innhold = les_fil(self.skriv(f"trns-{modus}.png", buffer.getvalue()))
                self.assertEqual(innhold.media_type, "image/png")
                with Image.open(io.BytesIO(innhold.data)) as ut:
                    self.assertEqual(ut.convert("RGBA").getpixel((30, 30))[3], 0)

    def test_hoyt_bilde_begrenses_pa_hoyden(self):
        innhold = les_fil(self.skriv("side.png", lag_bilde(1000, 3000)))
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.size, (523, 1568))

    def test_lite_bilde_skaleres_ikke_opp(self):
        innhold = les_fil(self.skriv("lite.jpeg", lag_bilde(300, 200, format="JPEG")))
        self.assertEqual(innhold.type, "jpg")
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.size, (300, 200))

    def test_png_med_gjennomsiktighet_forblir_png_med_alfa(self):
        raa = lag_bilde(2000, 1000, modus="RGBA")
        innhold = les_fil(self.skriv("skisse.png", raa))
        self.assertEqual(innhold.type, "png")
        self.assertEqual(innhold.media_type, "image/png")
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.format, "PNG")
            self.assertEqual(bilde.mode, "RGBA")
            self.assertEqual(bilde.size, (1568, 784))
            self.assertLess(bilde.getchannel("A").getextrema()[0], 255)

    def test_palett_png_med_gjennomsiktighet_forblir_png(self):
        bilde = Image.new("P", (40, 40), 0)
        bilde.putpalette([255, 255, 255, 0, 0, 0] + [0] * 762)
        bilde.putpixel((5, 5), 1)
        buffer = io.BytesIO()
        bilde.save(buffer, format="PNG", transparency=0)
        innhold = les_fil(self.skriv("palett.png", buffer.getvalue()))
        self.assertEqual(innhold.media_type, "image/png")

    def test_png_med_helt_dekkende_alfa_sendes_som_jpeg(self):
        raa = lag_bilde(800, 600, modus="RGBA", farge=(10, 120, 200, 255))
        innhold = les_fil(self.skriv("skjermbilde.png", raa))
        self.assertEqual(innhold.media_type, "image/jpeg")
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.format, "JPEG")

    def test_exif_retning_snus(self):
        exif = Image.Exif()
        exif[0x0112] = 6  # Rotert 90° med klokka.
        raa = lag_bilde(400, 200, format="JPEG", exif=exif)
        innhold = les_fil(self.skriv("mobil.jpg", raa))
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertEqual(bilde.size, (200, 400))

    def test_for_stor_etter_koding_skaleres_ned_til_den_holder(self):
        with mock.patch.object(fil, "MAKS_BILDE", 200_000):
            innhold = les_fil(self.skriv("stoy.png", stoy(1600, 1600)))
            self.assertLessEqual(len(innhold.data), fil.MAKS_BILDE)
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertLess(max(bilde.size), 1568)

    def test_gjennomsiktig_png_over_grensen_ved_1568_skaleres_ned(self):
        raa = stoy(1568, 1568, modus="RGBA")
        with mock.patch.object(fil, "MAKS_BILDE", 2 * 1024 * 1024):
            innhold = les_fil(self.skriv("stoy-alfa.png", raa))
            self.assertLessEqual(len(innhold.data), fil.MAKS_BILDE)
        self.assertEqual(innhold.media_type, "image/png")
        with Image.open(io.BytesIO(innhold.data)) as bilde:
            self.assertLess(max(bilde.size), 1568)

    def test_gir_opp_ved_200_px_med_for_stor(self):
        with mock.patch.object(fil, "MAKS_BILDE", 100):
            self.assertKIFeil("for_stor", self.skriv("stoy.png", stoy(1600, 1600)))

    def test_odelagt_bilde_gir_format(self):
        hel = lag_bilde(400, 300, format="JPEG")
        for navn, raa in (
            ("avkuttet.jpg", hel[: len(hel) // 2]),
            ("tekst.png", b"Dette er ikke et bilde"),
            ("gif.png", lag_bilde(10, 10, format="GIF")),
        ):
            with self.subTest(navn=navn):
                self.assertKIFeil("format", self.skriv(navn, raa))


class BildeOkTest(SimpleTestCase):
    def test_ekte_jpeg_og_png(self):
        self.assertTrue(bilde_ok(lag_bilde(20, 20, format="JPEG")))
        self.assertTrue(bilde_ok(lag_bilde(20, 20, format="PNG")))

    def test_falskt_odelagt_og_andre_formater(self):
        hel = lag_bilde(400, 300, format="JPEG")
        for raa in (
            b"",
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01",
            b"\xff\xd8\xff",
            hel[: len(hel) // 2],
            lag_bilde(10, 10, format="GIF"),
            lag_bilde(10, 10, format="BMP"),
        ):
            with self.subTest(raa=raa[:12]):
                self.assertFalse(bilde_ok(raa))

    def test_for_mange_piksler_avvises_for_dekoding(self):
        raa = lag_bilde(100, 100)
        with mock.patch.object(fil, "MAKS_PIKSLER", 100 * 100 - 1):
            self.assertFalse(bilde_ok(raa))
        with mock.patch.object(fil, "MAKS_PIKSLER", 100 * 100):
            self.assertTrue(bilde_ok(raa))


def bildeinnhold(media_type="image/jpeg", data=b"\xff\xd8bilde"):
    return Innhold("b" * 64, "jpg", data, media_type)


PPTX_TEKST = "Lysbilde 1\nHTML\nElementer og attributter i HTML-dokumenter."


@mock.patch.object(ki, "_tvunget", False)
@override_settings(
    TESTMODUS="0", ANTHROPIC_API_KEY="sk-ant-test", KI_MODELL="claude-test-modell"
)
class ForesporselTest(SimpleTestCase):
    """Blokkene som sendes til modellen. Klienten er falsk, så API-et kalles aldri."""

    def generer(self, innhold):
        klient = FalskKlient(svar=modellsvar(json.dumps(lag_quiz(10))))
        with mock.patch.object(generering, "_klient", return_value=klient):
            generer(innhold, "middels", 10, timeout=120)
        return klient.kall["messages"][0]["content"]

    def oppsummer(self, innhold):
        svar = {
            "sprak": "nb",
            "sammendrag": ["Et avsnitt."],
            "begreper": [{"begrep": "HTML", "forklaring": "Et språk."}],
        }
        klient = FalskKlient(svar=modellsvar(json.dumps(svar)))
        with mock.patch.object(generering, "_klient", return_value=klient):
            oppsummer(innhold, timeout=120)
        return klient.kall["messages"][0]["content"]

    def test_bilde_sendes_som_bildeblokk_i_generer_og_oppsummer(self):
        for media_type in ("image/jpeg", "image/png"):
            innhold = bildeinnhold(media_type)
            for navn, blokker in (
                ("generer", self.generer(innhold)),
                ("oppsummer", self.oppsummer(innhold)),
            ):
                with self.subTest(media_type=media_type, kall=navn):
                    self.assertEqual(
                        blokker[0],
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": base64.standard_b64encode(
                                    b"\xff\xd8bilde"
                                ).decode("ascii"),
                            },
                        },
                    )
                    self.assertEqual(blokker[-1]["type"], "text")
                    self.assertEqual(len(blokker), 2)

    def test_pptx_sendes_som_tekst_i_generer_og_oppsummer(self):
        innhold = Innhold("c" * 64, "pptx", PPTX_TEKST)
        for navn, blokker in (
            ("generer", self.generer(innhold)),
            ("oppsummer", self.oppsummer(innhold)),
        ):
            with self.subTest(kall=navn):
                self.assertEqual(
                    blokker[0],
                    {"type": "text", "text": f"<notat>\n{PPTX_TEKST}\n</notat>"},
                )

    def test_pdf_er_fortsatt_dokumentblokk(self):
        blokker = self.generer(Innhold("d" * 64, "pdf", b"%PDF-1.7"))
        self.assertEqual(blokker[0]["type"], "document")
        self.assertEqual(blokker[0]["source"]["media_type"], "application/pdf")

    def test_bilde_fra_les_fil_er_hoyst_1568_px_i_blokken(self):
        with tempfile.TemporaryDirectory() as mappe:
            sti = Path(mappe) / "tavle.png"
            sti.write_bytes(lag_bilde(3000, 2000))
            blokker = self.generer(les_fil(sti))
        data = base64.standard_b64decode(blokker[0]["source"]["data"])
        with Image.open(io.BytesIO(data)) as bilde:
            self.assertEqual(max(bilde.size), 1568)


class TestmodusTest(SimpleTestCase):
    """`manage.py test` tvinger testmodus på (AD-12)."""

    def setUp(self):
        klient = mock.patch.object(generering, "_klient")
        self.klient = klient.start()
        self.addCleanup(klient.stop)
        nett = mock.patch.object(
            socket.socket, "connect", side_effect=AssertionError("nettverkskall")
        )
        nett.start()
        self.addCleanup(nett.stop)

    def test_bilde_og_pptx_gir_standard_mock_merket_forhandslagret(self):
        for innhold in (bildeinnhold(), Innhold("c" * 64, "pptx", PPTX_TEKST)):
            with self.subTest(type=innhold.type):
                raatt = generer(innhold, "lett", 5, timeout=120)
                self.assertIs(raatt.forhandslagret, True)
                self.assertEqual(len(ki.sjekk(raatt.tekst, 5).sporsmal), 5)
        self.klient.assert_not_called()

    def test_bilde_gir_kort_merket_sammendrag(self):
        utkast = oppsummer(bildeinnhold(), 120)
        self.assertEqual(utkast.avsnitt, (oppsummering.TESTMODUS_BILDE,))
        self.assertEqual(utkast.begreper[0].begrep, "Testmodus")
        self.assertIs(utkast.testmodus, True)
        self.assertEqual(utkast.modell, oppsummering.TESTMODUS_MODELL)
        self.klient.assert_not_called()

    def test_pptx_gir_sammendrag_fra_teksten(self):
        with tempfile.TemporaryDirectory() as mappe:
            sti = Path(mappe) / "f.pptx"
            sti.write_bytes(
                lag_pptx(
                    [
                        (
                            "Semantisk HTML",
                            [
                                "Semantiske elementer beskriver innholdet i siden.",
                                "Skjermlesere bruker Landemerker for å navigere.",
                            ],
                        )
                    ]
                )
            )
            utkast = oppsummer(les_fil(sti), 120)
        self.assertIs(utkast.testmodus, True)
        self.assertNotIn(
            utkast.avsnitt[0],
            (oppsummering.TESTMODUS_INGEN_TEKST, oppsummering.TESTMODUS_BILDE),
        )
        self.assertIn("Semantiske elementer", " ".join(utkast.avsnitt))
        self.klient.assert_not_called()
