"""Tester for opplasting av flere notater som ZIP, med én quiz per notat (FR-33).

Én test per rad i I/O-matrisen i spec-zip-opplasting.md, og tester for sikker
utpakking (mapper, `__MACOSX`, zip-bombe, ZIP i ZIP), tilgang og den store PDF-en.
"""

import io
import re
import zipfile
from datetime import timedelta
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import Http404
from django.utils import timezone

import ki
from farequiz import feilmeldinger
from ki import fil as ki_fil
from ki.generering import _innhold_blokker
from studier.models import (
    Emne,
    Feilkode,
    Genereringsjobb,
    Jobbstatus,
    Notat,
    Quiz,
    Zipopplasting,
)
from studier.services import zip as zip_tjeneste
from studier.services.emner import slett_emne
from studier.services.generering import aktiv_jobb, kjor_steg, opprett_jobb
from studier.services.notater import MAKS_STORRELSE, valider_fil
from studier.services.sletting import slett_notat
from studier.services.zip import last_opp_zip
from studier.tests.fabrikk import lag_bruker
from studier.tests.test_last_opp import PDF, _docx
from studier.tests.test_slett_emne import MedFilerTestCase, _innlogget

TESTDOKUMENTER = Path(settings.BASE_DIR) / "testdokumenter"


def _zip(filer, komprimering=zipfile.ZIP_DEFLATED):
    """Bytene i en ZIP med `filer` ({sti: bytes}). En sti som slutter på / er en mappe."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", komprimering) as arkiv:
        for sti, innhold in filer.items():
            if sti.endswith("/"):
                arkiv.mkdir(sti.rstrip("/"))
            else:
                arkiv.writestr(sti, innhold)
    return buffer.getvalue()


def _opplastet(filer, navn="notater.zip"):
    return SimpleUploadedFile(navn, _zip(filer))


TRE_GYLDIGE = {
    "html.pdf": PDF,
    "css.docx": _docx("CSS handler om utseende."),
    "js.txt": "JavaScript gjør sider interaktive.".encode(),
}


class ZipTestCase(MedFilerTestCase):
    def setUp(self):
        super().setUp()
        self.emne = Emne.objects.create(eier=self.bruker, navn="Webutvikling")
        self.url = f"/emner/{self.emne.pk}/last-opp/"

    def _filer(self):
        return sorted(sti for sti in self.media.rglob("*") if sti.is_file())

    def _send(self, filer, navn="notater.zip", **data):
        return self.client.post(
            self.url,
            {
                "fil": _opplastet(filer, navn),
                "vanskelighetsgrad": "middels",
                "antall": "10",
                **data,
            },
        )

    def _steg(self, opplasting, vist=""):
        return self.client.post(f"/zip/{opplasting.pk}/steg/", {"vist": vist})

    def _kjor_alle(self, opplasting, maks=40):
        """Driver siden slik HTMX gjør, til den ikke spør mer. Gir siste svar."""
        vist = ""
        for _ in range(maks):
            svar = self._steg(opplasting, vist)
            html = svar.content.decode()
            treff = re.search(r'hx-vals=\'\{"vist": "([^"]*)"\}\'', html)
            if treff is None:
                return svar
            vist = treff.group(1)
        self.fail("Fremdriftssiden ble ikke ferdig.")

    def _sjekk_avvist(self, svar, tekst):
        self.assertEqual(svar.status_code, 200)
        self.assertRegex(
            svar.content.decode(),
            r'<p id="feil-fil" role="alert" tabindex="-1" autofocus[^>]*>'
            + re.escape(tekst)
            + "</p>",
        )
        self.assertEqual(Notat.objects.count(), 0)
        self.assertEqual(Genereringsjobb.objects.count(), 0)
        self.assertEqual(Zipopplasting.objects.count(), 0)
        self.assertEqual(self._filer(), [])


class VanligZipTest(ZipTestCase):
    def test_tre_filer_gir_tre_notater_og_tre_quizer_og_s4_til_slutt(self):
        svar = self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        self.assertRedirects(svar, f"/zip/{opplasting.pk}/")
        self.assertEqual(opplasting.emne, self.emne)
        self.assertEqual(
            (opplasting.vanskelighetsgrad, opplasting.antall), ("middels", 10)
        )
        self.assertEqual(opplasting.overhoppet, [])
        notater = list(Notat.objects.order_by("pk"))
        self.assertEqual([n.navn for n in notater], ["html", "css", "js"])
        self.assertEqual([n.filtype for n in notater], ["pdf", "docx", "txt"])
        self.assertEqual(len(self._filer()), 3)
        # Én jobb per notat, og alle venter til fremdriftssiden kjører dem.
        jobber = list(Genereringsjobb.objects.order_by("pk"))
        self.assertEqual([j.notat for j in jobber], notater)
        self.assertTrue(all(j.status == Jobbstatus.VENTER for j in jobber))
        self.assertTrue(all(j.zipopplasting == opplasting for j in jobber))

        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn("Lager quizer og sammendrag</h1>", html)
        self.assertIn("0 av 3 quizer og 0 av 3 sammendrag er klare.", html)
        self.assertIn(f'hx-post="/zip/{opplasting.pk}/steg/"', html)
        # Bare statuslinjen ligger i aria-live-regionen. Kortene står utenfor.
        self.assertRegex(
            html,
            r'<div id="fremdrift" aria-live="polite"[^>]*>\s*<p[^>]*>0 av 3 quizer og 0 av 3 sammendrag er klare\.</p>\s*</div>',
        )
        self.assertIn('<ol id="zip-liste"', html)

        svar = self._kjor_alle(opplasting)
        self.assertEqual(svar["HX-Redirect"], f"/emner/{self.emne.pk}/")
        self.assertEqual(Quiz.objects.count(), 3)
        for notat in notater:
            quiz = Quiz.objects.get(notat=notat)
            self.assertEqual(quiz.vanskelighetsgrad, "middels")
            self.assertEqual(quiz.sporsmal.count(), 10)
        # Ferdig side sender til emnet.
        self.assertRedirects(
            self.client.get(f"/zip/{opplasting.pk}/"), f"/emner/{self.emne.pk}/"
        )

    def test_quizene_vises_i_s4_s7_og_navigasjonspanelet(self):
        self._send(TRE_GYLDIGE)
        self._kjor_alle(Zipopplasting.objects.get())
        s4 = self.client.get(f"/emner/{self.emne.pk}/").content.decode()
        for notat in Notat.objects.all():
            quiz = notat.quizer.get()
            with self.subTest(notat=notat.navn):
                self.assertIn(f'href="/notater/{notat.pk}/"', s4[s4.index("<main") :])
                # Navigasjonspanelet på S4 lenker til quizkortet på S7.
                self.assertIn(
                    f'href="/notater/{notat.pk}/#quiz-{quiz.pk}"',
                    s4[: s4.index("<main")],
                )
                s7 = self.client.get(f"/notater/{notat.pk}/").content.decode()
                self.assertIn(f'id="quiz-{quiz.pk}"', s7)

    def test_jobbene_kjores_en_om_gangen(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        for _ in range(20):
            self._steg(opplasting, "x")
            statuser = list(
                Genereringsjobb.objects.order_by("pk").values_list("status", flat=True)
            )
            i_gang = [s for s in statuser if s not in ("venter", "ferdig", "feilet")]
            self.assertLessEqual(len(i_gang), 1, statuser)
            # Ingen jobb starter før de foran er ferdige.
            forste_venter = next(
                (i for i, s in enumerate(statuser) if s == "venter"), len(statuser)
            )
            self.assertTrue(
                all(s == "ferdig" for s in statuser[: max(forste_venter - 1, 0)]),
                statuser,
            )
            if all(s == "ferdig" for s in statuser):
                break
        self.assertEqual(Quiz.objects.count(), 3)

    def test_valgt_niva_og_antall_brukes(self):
        self._send(TRE_GYLDIGE, vanskelighetsgrad="vanskelig", antall="5")
        self._kjor_alle(Zipopplasting.objects.get())
        for quiz in Quiz.objects.all():
            self.assertEqual(quiz.vanskelighetsgrad, "vanskelig")
            self.assertEqual(quiz.sporsmal.count(), 5)

    def test_ugyldig_antall_gir_feil_og_ingenting_lagres(self):
        svar = self._send(TRE_GYLDIGE, antall="99")
        self.assertEqual(svar.status_code, 200)
        self.assertIn(feilmeldinger.ANTALL_UGYLDIG, svar.content.decode())
        self.assertEqual(Notat.objects.count(), 0)
        self.assertEqual(self._filer(), [])

    def test_uten_niva_og_antall_brukes_standardvalgene(self):
        svar = self.client.post(self.url, {"fil": _opplastet(TRE_GYLDIGE)})
        opplasting = Zipopplasting.objects.get()
        self.assertRedirects(svar, f"/zip/{opplasting.pk}/")
        self.assertEqual(
            (opplasting.vanskelighetsgrad, opplasting.antall), ("middels", 10)
        )

    def test_store_bokstaver_i_endelsen(self):
        svar = self._send(TRE_GYLDIGE, navn="NOTATER.ZIP")
        self.assertRedirects(svar, f"/zip/{Zipopplasting.objects.get().pk}/")

    def test_vanlig_fil_bryr_seg_ikke_om_antall(self):
        svar = self.client.post(
            self.url,
            {"fil": SimpleUploadedFile("a.txt", b"hei"), "antall": "999"},
        )
        notat = Notat.objects.get()
        self.assertRedirects(svar, f"/notater/{notat.pk}/")
        self.assertFalse(Genereringsjobb.objects.exists())

    def test_norske_tegn_i_filnavnet(self):
        self._send({"blåbær øl.txt": b"Om blaabaer."})
        self.assertEqual(Notat.objects.get().originalnavn, "blåbær øl.txt")


class BlandetZipTest(ZipTestCase):
    def test_ugyldige_filer_hoppes_over_med_grunnen(self):
        self._send(
            {
                "a.pdf": PDF,
                "video.mp4": b"\x00\x00\x00\x18ftypmp42",
                "b.txt": b"Et notat.",
                "tom.txt": b"",
            }
        )
        opplasting = Zipopplasting.objects.get()
        self.assertEqual(
            sorted(Notat.objects.values_list("navn", flat=True)), ["a", "b"]
        )
        self.assertEqual(
            opplasting.overhoppet,
            [
                {"navn": "video.mp4", "grunn": "formatet støttes ikke"},
                {"navn": "tom.txt", "grunn": "filen er tom"},
            ],
        )
        tekst = "Hoppet over: video.mp4 (formatet støttes ikke), tom.txt (filen er tom)"
        self.assertIn(tekst, self.client.get(f"/zip/{opplasting.pk}/").content.decode())
        # Med filer som er hoppet over, blir siden stående når alt er klart.
        svar = self._kjor_alle(opplasting)
        self.assertNotIn("HX-Redirect", svar.headers)
        self.assertEqual(Quiz.objects.count(), 2)
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn(tekst, html)
        # «Et notat.» er for kort til et sammendrag (for_lite_innhold, FR-36).
        self.assertIn("2 av 2 quizer og 1 av 2 sammendrag er klare.", html)
        self.assertIn(f'href="/emner/{self.emne.pk}/"', html[html.index("<main") :])
        self.assertIn("Gå til Webutvikling</a>", html)
        self.assertNotIn("hx-post", html)

    def test_feil_innhold_og_ulesbar_fil(self):
        self._send({"ok.txt": b"Et notat.", "falsk.pdf": b"ikke en pdf"})
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [{"navn": "falsk.pdf", "grunn": "filen kan ikke leses"}],
        )

    def test_fil_over_50_mb_hoppes_over_uten_a_leses_helt(self):
        with mock.patch.object(zip_tjeneste, "MAKS_STORRELSE", 100):
            self._send({"ok.txt": b"Et notat.", "stor.txt": b"x" * 200})
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [{"navn": "stor.txt", "grunn": "over 50 MB"}],
        )

    def test_fil_som_ikke_kan_leses(self):
        with mock.patch.object(zip_tjeneste, "_les", side_effect=[b"Et notat.", None]):
            self._send({"ok.txt": b"Et notat.", "skadet.txt": b"x"})
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [{"navn": "skadet.txt", "grunn": "filen kan ikke leses"}],
        )

    def test_skadet_fil_i_zip_hoppes_over(self):
        data = bytearray(
            _zip({"ok.txt": b"Et notat.", "skadet.txt": b"y" * 500}, zipfile.ZIP_STORED)
        )
        # Endre bytene til den andre fila, så CRC-en ikke stemmer.
        start = data.index(b"y" * 500) + 100
        data[start : start + 10] = b"z" * 10
        self.client.post(
            self.url,
            {
                "fil": SimpleUploadedFile("n.zip", bytes(data)),
                "vanskelighetsgrad": "lett",
                "antall": "5",
            },
        )
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [{"navn": "skadet.txt", "grunn": "filen kan ikke leses"}],
        )


class SikkerUtpakkingTest(ZipTestCase):
    def test_mapper_flates_ut_og_macosx_ignoreres(self):
        self._send(
            {
                "uke1/": b"",
                "uke1/a.pdf": PDF,
                "__MACOSX/uke1/._a.pdf": b"\x00\x05\x16\x07",
                ".DS_Store": b"\x00",
                "uke1/.skjult.txt": b"Skjult.",
                ".git/config": b"[core]",
            }
        )
        notat = Notat.objects.get()
        self.assertEqual((notat.navn, notat.originalnavn), ("a", "a.pdf"))
        self.assertEqual(Zipopplasting.objects.get().overhoppet, [])
        # Fila lagres med uuid-navn under brukerens mappe, aldri med stien fra ZIP-en.
        self.assertRegex(
            notat.fil.name, rf"^notater/{self.bruker.pk}/[0-9a-f-]{{36}}\.pdf$"
        )

    def test_sti_ut_av_mappen_brukes_ikke(self):
        self._send({"../../utenfor.txt": b"Et notat.", "/abs/rot.txt": b"Et notat."})
        self.assertEqual(
            sorted(Notat.objects.values_list("originalnavn", flat=True)),
            ["rot.txt", "utenfor.txt"],
        )
        for sti in self._filer():
            self.assertTrue(sti.is_relative_to(self.media / "notater"))

    def test_zip_i_zip_hoppes_over(self):
        indre = _zip({"inni.txt": b"Et notat."})
        self._send({"ok.txt": b"Et notat.", "indre.zip": indre})
        self.assertEqual(Notat.objects.get().navn, "ok")
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [{"navn": "indre.zip", "grunn": "formatet støttes ikke"}],
        )

    def test_zip_bombe_over_500_mb_utpakket_avvises(self):
        # Oppgitt størrelse i ZIP-en over grensen.
        with mock.patch.object(zip_tjeneste, "MAKS_ZIP", 1000):
            svar = self._send({"a.txt": b"a" * 600, "b.txt": b"b" * 600})
        self._sjekk_avvist(svar, feilmeldinger.ZIP_FOR_STOR)

    def test_faktisk_utpakket_storrelse_telles_ogsa(self):
        # Selv om den oppgitte summen er under grensen, telles bytene som leses.
        ekte_filer = zip_tjeneste._filer

        def lyver(arkiv):
            filer = ekte_filer(arkiv)
            for info, _ in filer:
                info.file_size = 1
            return filer

        with (
            mock.patch.object(zip_tjeneste, "MAKS_ZIP", 1000),
            mock.patch.object(zip_tjeneste, "_filer", side_effect=lyver),
        ):
            svar = self._send({"a.txt": b"a" * 600, "b.txt": b"b" * 600})
        self._sjekk_avvist(svar, feilmeldinger.ZIP_FOR_STOR)

    def test_noyaktig_50_filer_godtas(self):
        self._send({f"n{nr}.txt": b"Et notat." for nr in range(50)})
        self.assertEqual(Notat.objects.count(), 50)
        self.assertEqual(Genereringsjobb.objects.count(), 50)


class AvvistZipTest(ZipTestCase):
    def test_51_filer_avvises(self):
        svar = self._send({f"n{nr}.txt": b"Et notat." for nr in range(51)})
        self._sjekk_avvist(svar, feilmeldinger.ZIP_FOR_MANGE)

    def test_zip_over_500_mb_avvises(self):
        with mock.patch.object(zip_tjeneste, "MAKS_ZIP", 100):
            svar = self._send({"a.txt": b"Et notat." * 50})
        self._sjekk_avvist(svar, feilmeldinger.ZIP_FOR_STOR)

    def test_ingen_gyldige_filer(self):
        svar = self._send({"bilde.png": b"\x89PNG\r\n", "foto.jpg": b"\xff\xd8\xff"})
        self._sjekk_avvist(svar, feilmeldinger.ZIP_INGEN_GYLDIGE)

    def test_tom_zip(self):
        self._sjekk_avvist(self._send({}), feilmeldinger.ZIP_INGEN_GYLDIGE)

    def test_odelagt_zip(self):
        svar = self.client.post(
            self.url,
            {
                "fil": SimpleUploadedFile("notater.zip", b"PK\x03\x04 ikke en zip"),
                "vanskelighetsgrad": "middels",
                "antall": "10",
            },
        )
        self._sjekk_avvist(svar, feilmeldinger.ZIP_ODELAGT)

    def test_feil_midt_i_lagres_ingenting_og_filene_slettes(self):
        ekte = zip_tjeneste.last_opp
        kall = []

        def feiler_pa_den_tredje(*args, **kwargs):
            kall.append(1)
            if len(kall) == 3:
                raise RuntimeError("disken er full")
            return ekte(*args, **kwargs)

        with (
            mock.patch.object(
                zip_tjeneste, "last_opp", side_effect=feiler_pa_den_tredje
            ),
            self.assertRaises(RuntimeError),
        ):
            last_opp_zip(self.emne, _opplastet(TRE_GYLDIGE), self.bruker, "lett", 5)
        self.assertEqual(Notat.objects.count(), 0)
        self.assertEqual(Zipopplasting.objects.count(), 0)
        self.assertEqual(self._filer(), [])


class EnJobbFeilerTest(ZipTestCase):
    def test_feilet_jobb_viser_feilen_og_prov_igjen_og_neste_kjores_videre(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        css = Notat.objects.get(navn="css")
        ekte = ki.generer

        def timeout_for_css(innhold, *args, **kwargs):
            if innhold.type == "docx":
                raise ki.KIFeil(Feilkode.TIMEOUT, "test")
            return ekte(innhold, *args, **kwargs)

        with (
            mock.patch.object(ki, "generer", side_effect=timeout_for_css),
            self.assertLogs("studier.services.generering", "WARNING"),
        ):
            svar = self._kjor_alle(opplasting)
        self.assertNotIn("HX-Redirect", svar.headers)
        self.assertEqual(
            sorted(Quiz.objects.values_list("notat__navn", flat=True)), ["html", "js"]
        )
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn(feilmeldinger.GENERERING_FEIL["timeout"], html)
        self.assertIn("2 av 3 quizer og 3 av 3 sammendrag er klare.", html)
        self.assertIn(f'<input type="hidden" name="notat" value="{css.pk}">', html)
        self.assertIn('Prøv igjen<span class="sr-only"> for css</span>', html)

        # «Prøv igjen» lager en ny jobb for notatet, uten JavaScript.
        svar = self.client.post(f"/zip/{opplasting.pk}/", {"notat": css.pk})
        self.assertRedirects(svar, f"/zip/{opplasting.pk}/")
        ny = Genereringsjobb.objects.filter(notat=css).latest("pk")
        self.assertEqual((ny.status, ny.zipopplasting), (Jobbstatus.VENTER, opplasting))
        self.assertEqual((ny.vanskelighetsgrad, ny.antall), ("middels", 10))
        svar = self._kjor_alle(opplasting)
        self.assertEqual(svar["HX-Redirect"], f"/emner/{self.emne.pk}/")
        self.assertEqual(Quiz.objects.count(), 3)

    def test_prov_igjen_kjores_etter_jobben_som_er_i_gang(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        forste, andre, _tredje = Genereringsjobb.objects.order_by("pk")
        Genereringsjobb.objects.filter(pk=forste.pk).update(
            status=Jobbstatus.FEILET, feilkode=Feilkode.API_FEIL
        )
        Genereringsjobb.objects.filter(pk=andre.pk).update(status=Jobbstatus.LAGER)
        self.client.post(f"/zip/{opplasting.pk}/", {"notat": forste.notat_id})
        self._steg(opplasting)
        andre.refresh_from_db()
        self.assertEqual(andre.status, Jobbstatus.SJEKKER)
        ny = Genereringsjobb.objects.latest("pk")
        self.assertEqual(ny.status, Jobbstatus.VENTER)

    def test_ventende_jobb_far_ikke_timeout_og_fristen_starter_med_jobben(self):
        self._send(TRE_GYLDIGE)
        jobb = Genereringsjobb.objects.order_by("pk").last()
        gammel = timezone.now() - timedelta(minutes=30)
        Genereringsjobb.objects.filter(pk=jobb.pk).update(startet=gammel)
        self.assertEqual(aktiv_jobb(jobb.notat), jobb)
        jobb.refresh_from_db()
        self.assertEqual(jobb.status, Jobbstatus.VENTER)
        self.assertIs(kjor_steg(jobb.pk), True)
        jobb.refresh_from_db()
        self.assertEqual(jobb.status, Jobbstatus.LESER)
        self.assertGreater(jobb.startet, gammel + timedelta(minutes=29))

    def test_jobb_som_henger_far_timeout(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        forste = Genereringsjobb.objects.order_by("pk").first()
        Genereringsjobb.objects.filter(pk=forste.pk).update(
            status=Jobbstatus.LAGER, startet=timezone.now() - timedelta(minutes=5)
        )
        with self.assertLogs("studier.services.generering", "WARNING"):
            html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        forste.refresh_from_db()
        self.assertEqual(
            (forste.status, forste.feilkode), (Jobbstatus.FEILET, Feilkode.TIMEOUT)
        )
        self.assertIn(feilmeldinger.GENERERING_FEIL["timeout"], html)

    def test_slettet_notat_forsvinner_fra_siden(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        slett_notat(Notat.objects.get(navn="css"))
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn("0 av 2 quizer og 0 av 2 sammendrag er klare.", html)

    def test_slettet_emne_gir_sluttfragment(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        slett_emne(self.emne)
        svar = self._steg(opplasting)
        self.assertEqual(svar.status_code, 200)
        self.assertIn(feilmeldinger.NOTAT_FINNES_IKKE, svar.content.decode())
        self.assertNotIn("hx-post", svar.content.decode())


class TestmodusTest(ZipTestCase):
    def test_testdokumentene_gir_mock_svar(self):
        filer = {
            navn: (TESTDOKUMENTER / navn).read_bytes()
            for navn in ("javascript-og-dom.txt", "universell-utforming.docx")
        }
        self._send(filer)
        self._kjor_alle(Zipopplasting.objects.get())
        for quiz in Quiz.objects.all():
            with self.subTest(quiz=quiz.notat.navn):
                # Kjent testdokument: mock-svaret for akkurat det dokumentet (AD-12).
                self.assertIs(quiz.forhandslagret, False)
                self.assertEqual(quiz.sporsmal.count(), 10)


class TilgangTest(ZipTestCase):
    def test_uten_vilkar_gir_permission_denied(self):
        self.bruker.vilkar_godtatt = None
        self.bruker.save(update_fields=["vilkar_godtatt"])
        with self.assertRaises(PermissionDenied):
            last_opp_zip(self.emne, _opplastet(TRE_GYLDIGE), self.bruker, "lett", 5)
        self.assertEqual(Notat.objects.count(), 0)
        self.assertEqual(self._filer(), [])

    def test_post_uten_vilkar_sendes_til_vilkar(self):
        self.bruker.vilkar_godtatt = None
        self.bruker.save(update_fields=["vilkar_godtatt"])
        svar = self._send(TRE_GYLDIGE)
        self.assertRedirects(svar, "/vilkar/", fetch_redirect_response=False)
        self.assertEqual(Notat.objects.count(), 0)

    def test_annens_emne_gir_404(self):
        annen = _innlogget(lag_bruker("annen@eks.no"))
        with self.assertRaises(Http404):
            last_opp_zip(self.emne, _opplastet(TRE_GYLDIGE), annen, "lett", 5)
        self.assertEqual(Notat.objects.count(), 0)
        self.assertEqual(self._filer(), [])

    def test_ugyldig_valg_i_tjenesten(self):
        with self.assertRaises(ValueError):
            last_opp_zip(self.emne, _opplastet(TRE_GYLDIGE), self.bruker, "lett", 31)
        with self.assertRaises(ValueError):
            last_opp_zip(self.emne, _opplastet(TRE_GYLDIGE), self.bruker, "ekstrem", 5)
        self.assertEqual(Notat.objects.count(), 0)

    def test_andres_zip_side_gir_404_og_steg_sluttfragment(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        self.client.force_login(_innlogget(lag_bruker("annen@eks.no")))
        self.assertEqual(self.client.get(f"/zip/{opplasting.pk}/").status_code, 404)
        # Steg-svaret er det samme som for en ZIP som ikke finnes (8.12).
        steg = self._steg(opplasting)
        self.assertContains(steg, feilmeldinger.NOTAT_FINNES_IKKE)
        ukjent = self.client.post("/zip/999999/steg/", {"vist": ""})
        self.assertEqual(steg.content, ukjent.content)
        notat = Notat.objects.first()
        svar = self.client.post(f"/zip/{opplasting.pk}/", {"notat": notat.pk})
        self.assertEqual(svar.status_code, 404)
        self.assertTrue(
            all(j.status == Jobbstatus.VENTER for j in Genereringsjobb.objects.all())
        )

    def test_prov_igjen_for_notat_utenfor_zip_gir_404(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        annet = Notat.objects.create(
            emne=self.emne,
            fil="notater/x.txt",
            originalnavn="x.txt",
            navn="x",
            filtype="txt",
            storrelse=1,
        )
        for notat in (annet.pk, "abc", ""):
            with self.subTest(notat=notat):
                svar = self.client.post(f"/zip/{opplasting.pk}/", {"notat": notat})
                self.assertEqual(svar.status_code, 404)
        self.assertFalse(Genereringsjobb.objects.filter(notat=annet).exists())


class SkjemaTest(ZipTestCase):
    def test_s6_har_zip_valg_og_grensene_til_skriptet(self):
        html = self.client.get(self.url + "?videre=1").content.decode()
        self.assertIn(
            'accept=".pdf,.docx,.txt,.pptx,.jpg,.jpeg,.png,.zip,image/jpeg,image/png"',
            html,
        )
        self.assertIn(f'data-maks-zip="{zip_tjeneste.MAKS_ZIP}"', html)
        self.assertIn("data-feil-zip-for-stor=", html)
        self.assertIn("Quizer for en ZIP-fil</legend>", html)
        self.assertIn('name="vanskelighetsgrad" value="middels" checked', html)
        self.assertIn('name="antall" type="number" min="5" max="30"', html)
        self.assertIn('value="10"', html)

    def test_skriptet_godtar_zip_med_egen_grense(self):
        skript = (Path(settings.BASE_DIR) / "static/js/opplasting.js").read_text(
            encoding="utf-8"
        )
        self.assertIn('".zip"', skript)
        self.assertIn("maksZip", skript)


class StorPdfTest(MedFilerTestCase):
    def test_pdf_pa_40_mb_godtas(self):
        innhold = b"%PDF-1.7\n" + b"x" * (40 * 1024 * 1024)
        self.assertEqual(valider_fil(SimpleUploadedFile("stor.pdf", innhold)), "pdf")
        self.assertEqual(MAKS_STORRELSE, 50 * 1024 * 1024)

    def test_stor_pdf_sendes_som_tekst(self):
        sti = TESTDOKUMENTER / "html-struktur-og-semantikk.pdf"
        with mock.patch.object(ki_fil, "GRENSE_PDF_HEL", 1000):
            innhold = ki.les_fil(sti)
        self.assertEqual(innhold.type, "pdf")
        self.assertIsInstance(innhold.data, str)
        self.assertIn("HTML", innhold.data)
        blokker = _innhold_blokker(innhold, "middels", 10)
        self.assertEqual([b["type"] for b in blokker], ["text", "text"])
        self.assertTrue(blokker[0]["text"].startswith("<notat>"))

    def test_liten_pdf_sendes_fortsatt_hel(self):
        innhold = ki.les_fil(TESTDOKUMENTER / "html-struktur-og-semantikk.pdf")
        self.assertIsInstance(innhold.data, bytes)
        self.assertEqual(
            _innhold_blokker(innhold, "middels", 10)[0]["type"], "document"
        )

    def test_grensen_er_20_mb(self):
        self.assertEqual(ki_fil.GRENSE_PDF_HEL, 20 * 1024 * 1024)

    def test_stor_skannet_pdf_uten_tekst_gir_for_lite_innhold(self):
        sti = TESTDOKUMENTER / "http-skannet.pdf"
        with (
            mock.patch.object(ki_fil, "GRENSE_PDF_HEL", 1000),
            self.assertRaises(ki.KIFeil) as feil,
        ):
            ki.les_fil(sti)
        self.assertEqual(feil.exception.kode, "for_lite_innhold")

    def test_odelagt_stor_pdf_gir_for_stor(self):
        sti = self.media / "odelagt.pdf"
        sti.write_bytes(b"%PDF-1.4\n" + b"\x00" * 2000)
        with (
            mock.patch.object(ki_fil, "GRENSE_PDF_HEL", 1000),
            mock.patch.object(ki_fil.pypdf, "PdfReader", side_effect=ValueError),
            self.assertRaises(ki.KIFeil) as feil,
        ):
            ki.les_fil(sti)
        self.assertEqual(feil.exception.kode, "for_stor")


class OpprettJobbTest(ZipTestCase):
    def test_uten_zip_starter_jobben_som_for(self):
        notat = Notat.objects.create(
            emne=self.emne,
            fil="notater/x.txt",
            originalnavn="x.txt",
            navn="x",
            filtype="txt",
            storrelse=1,
        )
        jobb = opprett_jobb(notat, "lett", 5)
        self.assertEqual((jobb.status, jobb.zipopplasting), (Jobbstatus.LESER, None))


class ValideringTest(ZipTestCase):
    def test_tom_fil_til_tjenesten(self):
        with self.assertRaises(ValidationError):
            last_opp_zip(self.emne, None, self.bruker, "lett", 5)


class GrunnerOgNavnTest(ZipTestCase):
    def test_grunnene_er_skilt_fra_hverandre(self):
        self._send(
            {
                "ok.txt": b"Et notat.",
                "lysbilder.ppt": b"PK",
                "odelagt.docx": b"ikke en docx",
                "binaer.txt": b"\x00\x01",
                "tom.pdf": b"",
            }
        )
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [
                {"navn": "lysbilder.ppt", "grunn": "formatet støttes ikke"},
                {"navn": "odelagt.docx", "grunn": "filen kan ikke leses"},
                {"navn": "binaer.txt", "grunn": "filen kan ikke leses"},
                {"navn": "tom.pdf", "grunn": "filen er tom"},
            ],
        )

    def test_navn_i_cp850_uten_utf8_flagg(self):
        # Utforsker i Windows lagrer navn i cp850 uten UTF-8-flagget.
        data = _zip({"Xl.txt": b"Et notat."}, zipfile.ZIP_STORED)
        data = data.replace(b"Xl.txt", "øl.txt".encode("cp850"))
        with zipfile.ZipFile(io.BytesIO(data)) as arkiv:
            self.assertFalse(arkiv.infolist()[0].flag_bits & 0x800)
        self.client.post(
            self.url,
            {"fil": SimpleUploadedFile("n.zip", data), "antall": "10"},
        )
        self.assertEqual(Notat.objects.get().originalnavn, "øl.txt")

    def test_navn_i_utf8_uten_flagg(self):
        data = _zip({"XXl.txt": b"Et notat."}, zipfile.ZIP_STORED)
        data = data.replace(b"XXl.txt", "øl.txt".encode())
        self.client.post(self.url, {"fil": SimpleUploadedFile("n.zip", data)})
        self.assertEqual(Notat.objects.get().originalnavn, "øl.txt")

    def test_odelagt_lzma_gir_kan_ikke_leses(self):
        data = bytearray(
            _zip(
                {"ok.txt": b"Et notat.", "skadet.txt": b"Mer tekst. " * 200},
                zipfile.ZIP_LZMA,
            )
        )
        # Ødelegg de komprimerte bytene midt i den andre filen.
        start = data.index(b"skadet.txt") + len(b"skadet.txt") + 20
        data[start : start + 20] = b"\xff" * 20
        svar = self.client.post(
            self.url, {"fil": SimpleUploadedFile("n.zip", bytes(data))}
        )
        self.assertEqual(svar.status_code, 302)
        self.assertEqual(
            Zipopplasting.objects.get().overhoppet,
            [{"navn": "skadet.txt", "grunn": "filen kan ikke leses"}],
        )

    def test_over_1000_oppforinger_avvises(self):
        filer = {f"mappe{nr}/": b"" for nr in range(1000)}
        filer["ok.txt"] = b"Et notat."
        svar = self._send(filer)
        self._sjekk_avvist(svar, feilmeldinger.ZIP_FOR_MANGE_OPPFORINGER)


class ProvIgjenOgS7Test(ZipTestCase):
    def test_prov_igjen_lager_ingen_ny_jobb_nar_jobben_ikke_har_feilet(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        notat = Notat.objects.get(navn="css")
        for status in (Jobbstatus.VENTER, Jobbstatus.FERDIG):
            with self.subTest(status=status):
                Genereringsjobb.objects.filter(notat=notat).update(status=status)
                svar = self.client.post(f"/zip/{opplasting.pk}/", {"notat": notat.pk})
                self.assertRedirects(
                    svar, f"/zip/{opplasting.pk}/", fetch_redirect_response=False
                )
                self.assertEqual(Genereringsjobb.objects.filter(notat=notat).count(), 1)

    def test_prov_igjen_med_jobb_fra_s7_sender_til_s8(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        notat = Notat.objects.get(navn="css")
        Genereringsjobb.objects.filter(notat=notat).update(
            status=Jobbstatus.FEILET, feilkode=Feilkode.TIMEOUT
        )
        fra_s7 = opprett_jobb(notat, "lett", 5)
        svar = self.client.post(f"/zip/{opplasting.pk}/", {"notat": notat.pk})
        self.assertRedirects(
            svar, f"/jobber/{fra_s7.pk}/", fetch_redirect_response=False
        )
        self.assertEqual(Genereringsjobb.objects.filter(notat=notat).count(), 2)

    def test_s7_med_zip_jobb_sender_til_s8b(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        notat = Notat.objects.get(navn="css")
        html = self.client.get(f"/notater/{notat.pk}/").content.decode()
        self.assertIn(f'En quiz lages nå. <a href="/zip/{opplasting.pk}/"', html)
        svar = self.client.post(
            f"/notater/{notat.pk}/", {"vanskelighetsgrad": "lett", "antall": "5"}
        )
        self.assertRedirects(
            svar, f"/zip/{opplasting.pk}/", fetch_redirect_response=False
        )
        self.assertEqual(Genereringsjobb.objects.filter(notat=notat).count(), 1)

    def test_bare_endrede_kort_byttes_og_ny_feil_varsles(self):
        self._send(TRE_GYLDIGE)
        opplasting = Zipopplasting.objects.get()
        forste, andre, _ = Genereringsjobb.objects.order_by("pk")
        vist = ",".join(
            f"{j.pk}:{j.status}:venter" for j in Genereringsjobb.objects.order_by("pk")
        )
        with (
            mock.patch.object(ki, "les_fil", side_effect=ki.KIFeil(Feilkode.API_FEIL)),
            self.assertLogs("studier.services.generering", "WARNING"),
        ):
            # venter -> leser, og så feiler lesingen.
            self._steg(opplasting, vist)
            forste.refresh_from_db()
            vist = ",".join(
                f"{j.pk}:{j.status}:venter"
                for j in Genereringsjobb.objects.order_by("pk")
            )
            html = self._steg(opplasting, vist).content.decode()
        forste.refresh_from_db()
        self.assertEqual(forste.status, Jobbstatus.FEILET)
        rad = f'<li id="zip-rad-{forste.notat_id}" hx-swap-oob="outerHTML"'
        self.assertIn(rad, html)
        self.assertNotIn(f'id="zip-rad-{andre.notat_id}"', html)
        self.assertIn('<p role="alert" class="mb-2 font-semibold text-error">', html)
        self.assertIn("autofocus", html)
        self.assertIn(
            "html: Quizen ble ikke laget. 0 av 3 quizer og 0 av 3 sammendrag er klare.",
            html,
        )
