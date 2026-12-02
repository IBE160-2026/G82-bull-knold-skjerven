"""Tester for å gi notat nytt navn (FR-32, AD-14), én per rad i I/O-matrisen i spec 7.3."""

import importlib

from django.core.files.uploadedfile import SimpleUploadedFile

from farequiz import feilmeldinger
from studier.models import Notat
from studier.services.notater import last_opp, navn_fra_fil
from studier.tests.fabrikk import lag_bruker, lag_kjede
from studier.tests.test_generering import GenereringTestCase

migrering = importlib.import_module("studier.migrations.0002_notat_navn")


class NavnVedOpplastingTest(GenereringTestCase):
    def _last_opp(self, filnavn):
        return last_opp(self.emne, SimpleUploadedFile(filnavn, b"Tekst."), self.bruker)

    def test_filnavn_uten_endelse(self):
        notat = self._last_opp("HTML-forelesning.txt")
        self.assertEqual(notat.navn, "HTML-forelesning")
        self.assertEqual(notat.originalnavn, "HTML-forelesning.txt")
        self.assertEqual(str(notat), "HTML-forelesning")

    def test_fil_uten_stamme_far_hele_navnet(self):
        self.assertEqual(navn_fra_fil(".txt"), ".txt")

    def test_langt_filnavn_kuttes_til_100(self):
        notat = self._last_opp("a" * 120 + ".txt")
        self.assertEqual(notat.navn, "a" * 100)

    def test_migreringen_bruker_samme_regel(self):
        for originalnavn in [
            "a.txt",
            ".txt",
            "uke 3.forelesning.pdf",
            "x" * 130 + ".docx",
            "  .pdf",
        ]:
            with self.subTest(originalnavn=originalnavn):
                self.assertEqual(
                    migrering.navn_fra_fil(originalnavn), navn_fra_fil(originalnavn)
                )

    def test_migreringen_fyller_navn_for_notater_som_finnes(self):
        Notat.objects.filter(pk=self.notat.pk).update(navn="")
        from django.apps import apps

        migrering.fyll_navn(apps, None)
        self.notat.refresh_from_db()
        self.assertEqual(self.notat.originalnavn, "notat.txt")
        self.assertEqual(self.notat.navn, "notat")


class EndreNotatnavnTest(GenereringTestCase):
    def _url(self, notat=None):
        return f"/notater/{(notat or self.notat).pk}/navn/"

    def test_s7_viser_skjemaet_nederst_med_dagens_navn(self):
        html = self.client.get(self.notat_url).content.decode()
        self.assertIn(">Endre notatnavn</summary>", html)
        self.assertIn('value="notat"', html)
        self.assertIn("Navn på notatet", html)
        self.assertLess(
            html.index('id="historikk-overskrift"'),
            html.index(">Endre notatnavn</summary>"),
        )
        self.assertIn("<title>notat – FåreQuiz</title>", html)
        self.assertNotIn("notat.txt", html)

    def test_nytt_navn_trimmes_og_sender_til_s7(self):
        svar = self.client.post(self._url(), {"navn": "  Uke 3  "})
        self.assertRedirects(svar, self.notat_url)
        self.notat.refresh_from_db()
        self.assertEqual(self.notat.navn, "Uke 3")
        self.assertEqual(self.notat.originalnavn, "notat.txt")
        html = self.client.get(self.notat_url).content.decode()
        self.assertIn(">Uke 3</h1>", html)

    def test_tomt_navn_gir_feil_ved_feltet(self):
        svar = self.client.post(self._url(), {"navn": "   "})
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn(feilmeldinger.NAVN_TOMT, html)
        self.assertIn('<details class="mt-8" open>', html)
        self.assertIn('aria-invalid="true" aria-describedby="feil-endre-navn"', html)
        self.assertIn('id="feil-endre-navn" role="alert" tabindex="-1" autofocus', html)
        self.notat.refresh_from_db()
        self.assertEqual(self.notat.navn, "notat")

    def test_for_langt_navn(self):
        svar = self.client.post(self._url(), {"navn": "x" * 101})
        self.assertContains(svar, feilmeldinger.NAVN_FOR_LANGT)
        self.notat.refresh_from_db()
        self.assertEqual(self.notat.navn, "notat")

    def test_samme_navn_som_et_annet_notat_er_lov(self):
        annet = last_opp(self.emne, SimpleUploadedFile("b.txt", b"B."), self.bruker)
        self.client.post(self._url(), {"navn": "Uke 3"})
        self.client.post(self._url(annet), {"navn": "Uke 3"})
        self.assertEqual(Notat.objects.filter(navn="Uke 3").count(), 2)

    def test_andres_notat_gir_404(self):
        annen = lag_bruker("annen@eks.no")
        andres = lag_kjede(annen)[Notat]
        svar = self.client.post(self._url(andres), {"navn": "Hacket"})
        self.assertEqual(svar.status_code, 404)
        andres.refresh_from_db()
        self.assertNotEqual(andres.navn, "Hacket")

    def test_get_er_ikke_lov(self):
        self.assertEqual(self.client.get(self._url()).status_code, 405)

    def test_navnet_vises_pa_s4_og_i_brodsmuler(self):
        self.client.post(self._url(), {"navn": "Uke 3"})
        s4 = self.client.get(f"/emner/{self.emne.pk}/").content.decode()
        self.assertIn(">Uke 3</span>", s4)
        self.assertNotIn("notat.txt", s4)
