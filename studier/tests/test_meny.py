"""Tester for menyen og S14 etter designløkka, gruppe 5."""

import re

from django.test import TestCase

from studier.tests.fabrikk import godta, lag_bruker


class MenyTest(TestCase):
    def setUp(self):
        self.bruker = lag_bruker()
        godta(self.bruker)
        self.client.force_login(self.bruker)

    def _meny(self, url):
        html = self.client.get(url).content.decode()
        return re.search(
            r'<nav aria-label="Hovedmeny".*?</nav>', html, re.DOTALL
        ).group()

    def test_siden_man_star_pa_er_markert(self):
        for url, tekst in (
            ("/", "Oversikt"),
            ("/emner/ny/", "Nytt emne"),
            ("/konto/", "Konto"),
            ("/personvern/", "Personvernerklæring"),
        ):
            with self.subTest(url=url):
                meny = self._meny(url)
                self.assertEqual(meny.count('aria-current="page"'), 1)
                self.assertRegex(
                    meny,
                    rf'aria-current="page" class="[^"]*border-l-4[^"]*">{tekst}</a>',
                )

    def test_ingen_markering_pa_andre_sider(self):
        self.assertNotIn('aria-current="page"', self._meny("/finnes-ikke/"))


class FantIkkeTest(TestCase):
    def test_s14_har_kort_tekst_og_knapp(self):
        bruker = lag_bruker()
        godta(bruker)
        self.client.force_login(bruker)
        svar = self.client.get("/emner/999999/")
        self.assertEqual(svar.status_code, 404)
        html = svar.content.decode()
        self.assertIn(
            '<h1 id="fant-ikke-tittel" class="mb-4 text-2xl font-bold md:text-3xl">Fant ikke siden</h1>',
            html,
        )
        self.assertIn("Sjekk adressen, eller gå tilbake til Oversikt.", html)
        self.assertRegex(
            html, r'<a href="/" class="[^"]*bg-accent-strong[^"]*">Gå til Oversikt</a>'
        )
