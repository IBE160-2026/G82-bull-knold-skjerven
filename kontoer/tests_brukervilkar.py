"""Brukervilkårene: offentlig side, riktig modellnavn, ingen plassholdere og lenker til personvern."""

from django.test import TestCase


class BrukervilkarTest(TestCase):
    def test_offentlig_side_uten_innlogging(self):
        self.assertEqual(self.client.get("/brukervilkar/").status_code, 200)

    def test_riktig_modellnavn_og_ingen_plassholdere(self):
        html = self.client.get("/brukervilkar/").content.decode()
        self.assertIn("Claude Sonnet 5.5", html)
        self.assertNotIn("Haiku", html)
        self.assertNotIn("[sett inn", html)
        self.assertIn('href="/personvern/"', html)

    def test_vilkar_henviser_til_brukervilkar(self):
        from studier.tests.fabrikk import lag_bruker

        self.client.force_login(lag_bruker("vilkar@eks.no"))
        html = self.client.get("/vilkar/").content.decode()
        self.assertIn('href="/brukervilkar/"', html)
