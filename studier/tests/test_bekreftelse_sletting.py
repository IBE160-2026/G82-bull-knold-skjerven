"""Statusmelding etter sletting av notat (S13b → S4) og emne (S13 → S3), spec-bekreftelse-etter-sletting."""

import re

from django.contrib.messages import constants
from django.contrib.messages.storage.base import Message
from django.template.loader import render_to_string
from django.test import SimpleTestCase

from studier.models import Emne, Notat
from studier.tests.fabrikk import lag_kjede
from studier.tests.test_slett_emne import MedFilerTestCase

# Hele <p>-taggen med attributtene (gruppe 1) og teksten (gruppe 2).
MELDING = re.compile(r'<p (role="(?:status|alert)"[^>]*)>([^<]*)</p>')


def _meldinger(html):
    return MELDING.findall(html)


class BekreftelseEtterSlettingTest(MedFilerTestCase):
    def setUp(self):
        super().setUp()
        kjede = lag_kjede(self.bruker, "Web <b>utvikling</b>")
        self.emne = kjede[Emne]
        self.notat = kjede[Notat]
        self.notat.navn = "Forelesning <1>"
        self.notat.save(update_fields=["navn"])

    def _post(self, url):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(url, follow=True)

    def test_notat_gir_melding_pa_s4_en_gang(self):
        svar = self._post(f"/notater/{self.notat.pk}/slett/")
        self.assertRedirects(svar, f"/emner/{self.emne.pk}/")
        [(attributter, tekst)] = _meldinger(svar.content.decode())
        # Navnet escapes som alt annet innhold.
        self.assertEqual(tekst, "Notatet «Forelesning &lt;1&gt;» er slettet.")
        self.assertIn('role="status" tabindex="-1" autofocus', attributter)
        # Ny innlasting viser ikke meldingen igjen.
        html = self.client.get(f"/emner/{self.emne.pk}/").content.decode()
        self.assertEqual(_meldinger(html), [])

    def test_emne_gir_melding_pa_s3_en_gang(self):
        svar = self._post(f"/emner/{self.emne.pk}/slett/")
        self.assertRedirects(svar, "/")
        [(attributter, tekst)] = _meldinger(svar.content.decode())
        self.assertEqual(tekst, "Emnet «Web &lt;b&gt;utvikling&lt;/b&gt;» er slettet.")
        self.assertIn('role="status" tabindex="-1" autofocus', attributter)
        self.assertEqual(_meldinger(self.client.get("/").content.decode()), [])

    def test_get_pa_slettesidene_gir_ingen_melding(self):
        for url in (
            f"/notater/{self.notat.pk}/slett/",
            f"/emner/{self.emne.pk}/slett/",
        ):
            self.client.get(url)
        html = self.client.get(f"/emner/{self.emne.pk}/").content.decode()
        self.assertEqual(_meldinger(html), [])
        self.assertEqual(_meldinger(self.client.get("/").content.decode()), [])


class MeldingsmalTest(SimpleTestCase):
    def _vis(self, *meldinger):
        return _meldinger(
            render_to_string("partials/meldinger.html", {"messages": list(meldinger)})
        )

    def test_bare_forste_melding_far_autofocus(self):
        forste, andre = self._vis(
            Message(constants.SUCCESS, "Første"), Message(constants.INFO, "Andre")
        )
        self.assertEqual((forste[1], andre[1]), ("Første", "Andre"))
        self.assertIn("autofocus", forste[0])
        self.assertNotIn("autofocus", andre[0])
        for attributter, _ in (forste, andre):
            self.assertIn('role="status"', attributter)
            self.assertIn("border-l-success", attributter)

    def test_feil_og_advarsel_er_alert_med_feilfarge(self):
        for niva in (constants.ERROR, constants.WARNING):
            [(attributter, _)] = self._vis(Message(niva, "Noe gikk galt."))
            self.assertIn('role="alert"', attributter)
            self.assertIn("border-l-error", attributter)
            self.assertNotIn("border-l-success", attributter)
