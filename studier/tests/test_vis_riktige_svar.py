"""Tester for «Vis riktige svar» på S11 og S12-resultatet (FR-35, AD-20).

Endret etter brukertest 6.5 (F2): boksen viser spørsmålene som ble besvart riktig,
med begrunnelse. Fasiten for feil svar står ingen steder før spørsmålet er lært.
"""

from django.utils import timezone

from studier.models import Feilbankrad, Okt, Quiz, Sporsmal
from studier.services import dekningsgrad
from studier.services.okter import lever_okt, start_eller_fortsett_okt
from studier.services.sporsmal import meld_sporsmal
from studier.tests.fabrikk import del_fasitboks
from studier.tests.test_oving_resultat import OvingResultatTestCase


class VisRiktigeSvarTestCase(OvingResultatTestCase):
    def _forsok(self, riktige):
        """Levert forsøk på `self.quiz`, riktig på numrene i `riktige`."""
        okt = self._okt()
        nr_for = {rad["sporsmal"]: nr for nr, rad in enumerate(okt.innhold, start=1)}
        self._svar_med(okt, lambda s: nr_for[s.pk] in riktige)
        lever_okt(okt)
        return okt

    def _sporsmal(self, okt, nr):
        return Sporsmal.objects.get(pk=okt.innhold[nr - 1]["sporsmal"])

    def _riktig(self, sporsmal):
        return sporsmal.alternativer.get(er_riktig=True).tekst

    def _del(self, okt):
        return del_fasitboks(self._resultat(okt)[1])


class MatriseTest(VisRiktigeSvarTestCase):
    def test_s11_med_feil(self):
        okt = self._forsok({1, 2})
        resten, boks = self._del(okt)
        self.assertIsNotNone(boks)
        self.assertIn(
            '<summary class="inline-flex min-h-11 cursor-pointer', boks.split(">", 1)[1]
        )
        self.assertIn('<span class="fasitboks-pil" aria-hidden="true">▸</span>', boks)
        self.assertIn("Vis riktige svar (2)</summary>", boks)
        self.assertEqual(boks.count("Ditt svar var riktig:"), 2)
        for nr in (1, 2):
            s = self._sporsmal(okt, nr)
            self.assertIn(f"<strong>{nr}. {s.tekst}</strong>", boks)
            self.assertIn(f"Ditt svar var riktig: <span>{self._riktig(s)}</span>", boks)
            self.assertIn(f"Begrunnelse: <span>{s.begrunnelse}</span>", boks)
            # Begrunnelsen står ikke ellers på siden.
            self.assertNotIn(s.begrunnelse, resten)
        for nr in (3, 4, 5):
            # Feil svar: verken i boksen eller ellers på siden (AD-20).
            s = self._sporsmal(okt, nr)
            self.assertNotIn(f"{nr}. {s.tekst}", boks)
            self.assertNotIn(self._riktig(s), resten + boks)
            self.assertNotIn(s.begrunnelse, resten + boks)
        self.assertNotIn("Riktig svar", resten)
        self.assertNotIn("Begrunnelse", resten)
        # Etter svarlista og før knappene.
        html = self._resultat(okt)[1]
        start = html.index('<details class="fasitboks')
        self.assertLess(html.index(">Svar</h2>"), start)
        slutt = html.index("</details>", start)
        self.assertLess(slutt, html.index(">Tilbake til notatet<"))

    def test_alt_feil_gir_ingen_boks(self):
        _, boks = self._del(self._forsok(set()))
        self.assertIsNone(boks)

    def test_alt_feil_i_oving_gir_ingen_boks(self):
        _, okt = self._levert_oving(k=(0, 0), riktig=False)
        _, boks = self._del(okt)
        self.assertIsNone(boks)

    def test_alt_riktig(self):
        okt = self._forsok({1, 2, 3, 4, 5})
        _, boks = self._del(okt)
        self.assertIn("Vis riktige svar (5)</summary>", boks)
        self.assertEqual(boks.count("Begrunnelse:"), 5)

    def test_s12_med_feil_og_laert(self):
        aapne = self._rader(2, 0)
        self._sett_k(aapne[0], 1)
        _, okt = self._start()
        self._svar_med(okt, lambda s: s.pk == aapne[0].pk)
        lever_okt(okt)
        resten, boks = self._del(okt)
        self.assertIn('class="ovemodus"', resten)
        feil, laert = aapne[1], aapne[0]
        # Det feil besvarte står ingen steder med fasit.
        self.assertNotIn(feil.tekst, boks)
        self.assertNotIn(self._riktig(feil), resten + boks)
        self.assertNotIn(feil.begrunnelse, resten + boks)
        # Det lærte står i Lært-seksjonen som før, og i boksen fordi svaret var riktig.
        self.assertIn(f"Begrunnelse: <span>{laert.begrunnelse}</span>", resten)
        self.assertIn(laert.begrunnelse, boks)
        self.assertIn("Vis riktige svar (1)</summary>", boks)

    def test_laert_senere_star_i_raden_og_ikke_i_boksen(self):
        okt = self._forsok({2, 3, 4, 5})
        s1 = self._sporsmal(okt, 1)
        Feilbankrad.objects.filter(sporsmal=s1).update(laert_tidspunkt=timezone.now())
        resten, boks = self._del(okt)
        self.assertIn(f"Riktig svar: <span>{self._riktig(s1)}</span>", resten)
        self.assertNotIn(s1.tekst, boks)
        self.assertIn("Vis riktige svar (4)</summary>", boks)

    def test_meldt(self):
        okt = self._forsok({1, 2, 3, 4})
        s1, s5 = self._sporsmal(okt, 1), self._sporsmal(okt, 5)
        meld_sporsmal(s1)
        meld_sporsmal(s5)
        resten, boks = self._del(okt)
        # Riktig besvart og meldt: i boksen med merknaden.
        self.assertIn(f"Begrunnelse: <span>{s1.begrunnelse}</span>", boks)
        self.assertEqual(
            boks.count(
                "Du har meldt spørsmålet som feil eller uklart,"
                " så begrunnelsen kan være feil."
            ),
            1,
        )
        # Feil besvart og meldt: ingen fasit noen steder.
        self.assertIn('<span class="font-semibold">Meldt som feil</span>', resten)
        self.assertNotIn(s5.begrunnelse, resten + boks)
        self.assertNotIn(self._riktig(s5), resten + boks)

    def test_meldt_og_laert(self):
        """Lært, meldt og besvart feil: raden har ingen fasit (FR-31), og boksen har den ikke."""
        okt = self._forsok({1, 2, 3, 4})
        s5 = self._sporsmal(okt, 5)
        Feilbankrad.objects.filter(sporsmal=s5).update(laert_tidspunkt=timezone.now())
        meld_sporsmal(s5)
        resten, boks = self._del(okt)
        self.assertIn("Vis riktige svar (4)</summary>", boks)
        self.assertNotIn(s5.begrunnelse, resten + boks)
        self.assertNotIn("Riktig svar", resten)

    def test_hjelperen_ser_en_apen_boks(self):
        with self.assertRaises(AssertionError):
            del_fasitboks(
                '<details class="fasitboks mt-6" open><summary>x</summary></details>'
            )
        with self.assertRaises(AssertionError):
            del_fasitboks(
                '<details open class="fasitboks"><summary>x</summary></details>'
            )

    def test_ingen_endring(self):
        okt = self._forsok({1})
        for_rader = list(Feilbankrad.objects.order_by("pk").values())
        for_dekning = dekningsgrad.for_notat(self.notat)
        for _ in range(2):
            self._resultat(okt)
        self.assertEqual(list(Feilbankrad.objects.order_by("pk").values()), for_rader)
        self.assertEqual(dekningsgrad.for_notat(self.notat), for_dekning)
        okt.refresh_from_db()
        self.assertEqual((okt.poengsum, okt.antall), (1, 5))
        self.assertEqual(Okt.objects.count(), 1)

    def test_sporsmalssidene_lekker_ikke(self):
        forsok = self._forsok({1})
        _, boks = self._del(forsok)
        self.assertIsNotNone(boks)
        oving = start_eller_fortsett_okt(notat=self.notat)
        nytt = self._okt()
        for okt in (oving, nytt):
            for nr in range(1, len(okt.innhold) + 1):
                with self.subTest(type=okt.type, nr=nr):
                    s = self._sporsmal(okt, nr)
                    svar = self.client.get(f"/okter/{okt.pk}/sporsmal/{nr}/")
                    html = svar.content.decode()
                    self.assertNotIn(s.begrunnelse, html)
                    self.assertNotIn("er_riktig", html)
                    self.assertNotIn("Vis riktige svar", html)
                    self.assertNotIn("begrunnelse", svar.context)
                    self.assertNotIn("er_riktig", svar.context)
                    for alternativ in svar.context["alternativer"]:
                        self.assertEqual(set(alternativ), {"id", "tekst"})

    def test_sprak(self):
        Quiz.objects.filter(pk=self.quiz.pk).update(sprak="en")
        okt = self._forsok({1, 2, 3, 4})
        s1 = self._sporsmal(okt, 1)
        _, boks = self._del(okt)
        self.assertIn(f'<strong lang="en">1. {s1.tekst}</strong>', boks)
        self.assertIn(
            f'Ditt svar var riktig: <span lang="en">{self._riktig(s1)}</span>', boks
        )
        self.assertIn(f'Begrunnelse: <span lang="en">{s1.begrunnelse}</span>', boks)
