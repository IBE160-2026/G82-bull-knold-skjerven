"""Tester for å øve på feil for et helt emne (FR-22, AD-6, AD-8, AD-16), én per rad i I/O-matrisen i spec 7.2."""

import importlib
import re
from datetime import timedelta

from django.apps import apps
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.utils import timezone

from farequiz.views import _fortsett_rader
from studier.models import Emne, Feilbankrad, Okt, Oktstatus, Okttype, Sporsmal
from studier.services.notater import last_opp
from studier.services.okter import lagre_svar, lever_okt, start_eller_fortsett_okt
from studier.tests.fabrikk import lag_bruker, lag_kjede
from studier.tests.test_okter import OktTestCase

migrering = importlib.import_module("studier.migrations.0003_okt_emne")


class EmneovingTestCase(OktTestCase):
    def setUp(self):
        super().setUp()
        self.notat_b = last_opp(
            self.emne, SimpleUploadedFile("b.txt", b"B."), self.bruker
        )
        self.quiz_b = self._quiz(self.notat_b)
        self.emne_url = f"/emner/{self.emne.pk}/"
        self.ov_url = f"/emner/{self.emne.pk}/ov/"
        # To åpne rader i notat A, én i B, én meldt og én lært. Radene får stigende tid.
        a = list(self.quiz.sporsmal.order_by("id"))
        b = list(self.quiz_b.sporsmal.order_by("id"))
        start = timezone.now() - timedelta(hours=1)
        self.aapne = [b[0], a[0], a[1]]
        for i, s in enumerate(self.aapne):
            rad = Feilbankrad.objects.create(sporsmal=s)
            Feilbankrad.objects.filter(pk=rad.pk).update(
                opprettet=start + timedelta(minutes=i)
            )
        Feilbankrad.objects.create(sporsmal=a[2])
        Sporsmal.objects.filter(pk=a[2].pk).update(meldt_tidspunkt=timezone.now())
        Feilbankrad.objects.create(sporsmal=a[3], laert_tidspunkt=timezone.now())

    def _start(self):
        svar = self.client.post(self.ov_url)
        okt = (
            Okt.objects.filter(type=Okttype.OVING, notat__isnull=True)
            .order_by("-pk")
            .first()
        )
        return svar, okt

    def _svar_alle(self, okt, riktig=True):
        for rad in okt.innhold:
            s = Sporsmal.objects.get(pk=rad["sporsmal"])
            lagre_svar(okt, s, s.alternativer.filter(er_riktig=riktig).first())


class EmneovingTest(EmneovingTestCase):
    def test_knappen_pa_s4_teller_alle_notatene(self):
        html = self.client.get(self.emne_url).content.decode()
        self.assertIn('<h2 id="ov-overskrift"', html)
        self.assertIn("Øv på feilene fra alle notatene i emnet.", html)
        self.assertIn(f'action="{self.ov_url}"', html)
        self.assertIn("Øv på feil (3)</button>", html)
        # SAM-08: notatene og quizene står over «Øv på feil», og boksene for slett og navn nederst.
        # H2-en «Notater og quizer» er bare for skjermleser (3.12), og står før første notatkort.
        self.assertRegex(
            html, r'<h2[^>]*class="[^"]*\bsr-only\b[^"]*"[^>]*>Notater og quizer</h2>'
        )
        self.assertLess(
            html.index("Notater og quizer"),
            html.index('<ul class="flex flex-col gap-3">'),
        )
        self.assertLess(
            html.index("Notater og quizer"), html.index('id="ov-overskrift"')
        )
        self.assertLess(html.index('id="ov-overskrift"'), html.index(">Slett emne</a>"))

    def test_start_for_emnet(self):
        svar, okt = self._start()
        self.assertRedirects(svar, self._url(okt, 1), fetch_redirect_response=False)
        self.assertEqual(okt.type, Okttype.OVING)
        self.assertEqual(okt.emne, self.emne)
        self.assertIsNone(okt.notat)
        self.assertIsNone(okt.quiz)
        self.assertEqual(
            [r["sporsmal"] for r in okt.innhold], [s.pk for s in self.aapne]
        )

    def test_fortsett_samme_okt(self):
        _, okt = self._start()
        rad = okt.innhold[0]
        s = Sporsmal.objects.get(pk=rad["sporsmal"])
        lagre_svar(okt, s, s.alternativer.first())
        svar = self.client.post(self.ov_url)
        self.assertRedirects(svar, self._url(okt, 2), fetch_redirect_response=False)
        self.assertEqual(Okt.objects.filter(type=Okttype.OVING).count(), 1)
        html = self.client.get(self.emne_url).content.decode()
        self.assertIn("Påbegynt – spørsmål 2 av 3", html)

    def test_tom_feilbank_gir_last_knapp_og_ingen_okt(self):
        Feilbankrad.objects.update(laert_tidspunkt=timezone.now())
        html = self.client.get(self.emne_url).content.decode()
        self.assertIn('aria-disabled="true"', html)
        self.assertIn("Ingen spørsmål i feilbanken", html)
        svar = self.client.post(self.ov_url)
        self.assertRedirects(svar, self.emne_url, fetch_redirect_response=False)
        self.assertFalse(Okt.objects.filter(type=Okttype.OVING).exists())

    def test_omfangene_er_uavhengige(self):
        notatovning = start_eller_fortsett_okt(notat=self.notat)
        self.assertEqual(len(notatovning.innhold), 2)
        html = self.client.get(self.emne_url).content.decode()
        self.assertIn("Øv på feil (3)</button>", html)
        _, emneovning = self._start()
        self.assertNotEqual(emneovning.pk, notatovning.pk)
        self.assertEqual(len(emneovning.innhold), 3)
        s7 = self.client.get(self.notat_url).content.decode()
        self.assertIn("Påbegynt – spørsmål 1 av 2", s7)

    def test_resultat_etter_emneovning(self):
        _, okt = self._start()
        # Alt feil: alle tre blir igjen i feilbanken.
        self._svar_alle(okt, riktig=False)
        lever_okt(okt)
        html = self.client.get(f"/okter/{okt.pk}/resultat/").content.decode()
        self.assertIn(f'action="{self.ov_url}"', html)
        self.assertIn("Øv på feil (3)</button>", html)
        self.assertRegex(
            html,
            rf'href="{self.emne_url}" class="[^"]*border-border-control[^"]*">Tilbake til emnet</a>',
        )
        self.assertIn(">Avslutt</a>", html)
        self.assertNotIn("Tilbake til notatet", html)
        self.assertNotIn("Ta på nytt", html)
        rekkefolge = [
            html.index("Øv på feil (3)</button>"),
            html.index("Tilbake til emnet"),
            html.index(">Avslutt</a>"),
        ]
        self.assertEqual(rekkefolge, sorted(rekkefolge))

    def test_sidene_i_okten_viser_emnet(self):
        _, okt = self._start()
        sider = {
            "S9": self.client.get(self._url(okt, 1)).content.decode(),
            "S10": self.client.get(f"/okter/{okt.pk}/lever/").content.decode(),
        }
        self._svar_alle(okt, riktig=False)
        lever_okt(okt)
        sider["S12"] = self.client.get(f"/okter/{okt.pk}/resultat/").content.decode()
        sider["meld"] = self.client.get(f"/okter/{okt.pk}/meld/1/").content.decode()
        for navn, html in sider.items():
            with self.subTest(side=navn):
                self.assertRegex(
                    html, r"<title>[^<]* – Webutvikling – FåreQuiz</title>"
                )
                self.assertIn('aria-label="Tilbake til Webutvikling"', html)
                nav = re.search(
                    r'<nav aria-label="Brødsmuler".*?</nav>', html, re.DOTALL
                ).group()
                self.assertIn(f'href="{self.emne_url}"', nav)
                self.assertNotIn("/notater/", nav)

    def test_s3_viser_alle_notater(self):
        _, okt = self._start()
        rader = _fortsett_rader(self.bruker)
        rad = next(r for r in rader if r["okt"].pk == okt.pk)
        self.assertEqual(rad["tittel"], "Øv på feil, 3 spørsmål")
        self.assertEqual(rad["notat"], "alle notater")
        html = self.client.get("/").content.decode()
        self.assertIn("Webutvikling · alle notater · spørsmål 1 av 3", html)

    def test_andres_emne_gir_404(self):
        annen = lag_bruker("annen@eks.no")
        andres = lag_kjede(annen)[Emne]
        svar = self.client.post(f"/emner/{andres.pk}/ov/")
        self.assertEqual(svar.status_code, 404)
        self.assertFalse(Okt.objects.filter(emne=andres, notat__isnull=True).exists())


class ModellTest(EmneovingTestCase):
    def test_migreringen_fyller_emne(self):
        okt = start_eller_fortsett_okt(self.quiz)
        self.assertEqual(okt.emne, self.emne)
        # Simulerer en økt fra før migreringen ved å peke `emne` til et annet emne og fylle på nytt.
        annet = Emne.objects.create(eier=self.bruker, navn="Annet")
        Okt.objects.filter(pk=okt.pk).update(emne=annet)
        migrering.fyll_emne(apps, None)
        okt.refresh_from_db()
        self.assertEqual(okt.emne, self.emne)

    def test_en_pabegynt_emneovning_per_emne(self):
        start_eller_fortsett_okt(emne=self.emne)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Okt.objects.create(
                emne=self.emne,
                notat=None,
                type=Okttype.OVING,
                status=Oktstatus.PABEGYNT,
            )

    def test_forsok_uten_notat_er_ikke_lov(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Okt.objects.create(
                emne=self.emne, notat=None, quiz=self.quiz, type=Okttype.FORSOK
            )

    def test_save_setter_emne_fra_notat(self):
        okt = Okt.objects.create(notat=self.notat, quiz=self.quiz, type=Okttype.FORSOK)
        self.assertEqual(okt.emne_id, self.emne.pk)

    def test_gi_noyaktig_en(self):
        with self.assertRaises(ValueError):
            start_eller_fortsett_okt(notat=self.notat, emne=self.emne)
