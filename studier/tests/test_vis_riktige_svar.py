"""Tester for boksene på S11 og S12-resultatet (FR-35, AD-20).

`MatriseTest` gjelder «Se fasit for feil svar», én per rad i I/O-matrisen i
spec-vis-riktige-svar. `RiktigeSvarTest` gjelder «Vis riktige svar», som kom etter
brukertest 6.5 (F2).
"""

from django.utils import timezone

from studier.models import Feilbankrad, Okt, Quiz, Sporsmal, Svar
from studier.services import dekningsgrad
from studier.services.okter import lever_okt, start_eller_fortsett_okt
from studier.services.sporsmal import meld_sporsmal
from studier.tests.fabrikk import del_fasitboks, del_riktigboks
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
        self.assertIn("Se fasit for feil svar (3)</summary>", boks)
        self.assertEqual(boks.count("Riktig svar:"), 3)
        for nr in (3, 4, 5):
            s = self._sporsmal(okt, nr)
            riktig = s.alternativer.get(er_riktig=True).tekst
            self.assertIn(f"<strong>{nr}. {s.tekst}</strong>", boks)
            ditt = Svar.objects.get(okt=okt, sporsmal=s).alternativ.tekst
            self.assertIn(f"Ditt svar: <span>{ditt}</span>", boks)
            self.assertIn(f"Riktig svar: <span>{riktig}</span>", boks)
            self.assertIn(f"Begrunnelse: <span>{s.begrunnelse}</span>", boks)
            # Ikke ellers på siden, heller ikke i radene.
            self.assertNotIn(riktig, resten)
            self.assertNotIn(s.begrunnelse, resten)
        for nr in (1, 2):
            self.assertNotIn(f"{nr}. {self._sporsmal(okt, nr).tekst}", boks)
        self.assertNotIn("Riktig svar", resten)
        self.assertNotIn("Begrunnelse", resten)
        # Etter svarlista og før knappene.
        html = self._resultat(okt)[1]
        start = html.index('<details class="fasitboks')
        self.assertLess(html.index(">Svar</h2>"), start)
        slutt = html.index("</details>", start)
        self.assertLess(slutt, html.index(">Tilbake til notatet<"))

    def test_alt_riktig_gir_ingen_boks(self):
        _, boks = self._del(self._forsok({1, 2, 3, 4, 5}))
        self.assertIsNone(boks)
        _, okt = self._levert_oving(k=(0, 0))
        _, boks = self._del(okt)
        self.assertIsNone(boks)

    def test_s12_med_feil_og_laert(self):
        aapne = self._rader(2, 0)
        self._sett_k(aapne[0], 1)
        _, okt = self._start()
        self._svar_med(okt, lambda s: s.pk == aapne[0].pk)
        lever_okt(okt)
        resten, boks = self._del(okt)
        self.assertIn('class="ovemodus"', resten)
        feil, laert = aapne[1], aapne[0]
        self.assertIn(feil.alternativer.get(er_riktig=True).tekst, boks)
        self.assertIn(feil.begrunnelse, boks)
        self.assertNotIn(feil.begrunnelse, resten)
        # Det lærte står i Lært-seksjonen som før, og ikke i boksen.
        self.assertNotIn(laert.tekst, boks)
        self.assertIn(f"Begrunnelse: <span>{laert.begrunnelse}</span>", resten)
        self.assertEqual(boks.count("Riktig svar:"), 1)

    def test_laert_senere_star_i_raden_og_ikke_i_boksen(self):
        okt = self._forsok({2, 3, 4, 5})
        s1 = self._sporsmal(okt, 1)
        Feilbankrad.objects.filter(sporsmal=s1).update(laert_tidspunkt=timezone.now())
        resten, boks = self._del(okt)
        self.assertIsNone(boks)
        riktig = s1.alternativer.get(er_riktig=True).tekst
        self.assertIn(f"Riktig svar: <span>{riktig}</span>", resten)

    def test_meldt(self):
        okt = self._forsok({1, 2, 3, 4})
        s5 = self._sporsmal(okt, 5)
        meld_sporsmal(s5)
        resten, boks = self._del(okt)
        self.assertIn(f"Begrunnelse: <span>{s5.begrunnelse}</span>", boks)
        self.assertIn(
            "Du har meldt spørsmålet som feil eller uklart, så fasiten kan være feil.",
            boks,
        )
        self.assertIn('<span class="font-semibold">Meldt som feil</span>', resten)
        self.assertNotIn(s5.begrunnelse, resten)
        self.assertNotIn(s5.alternativer.get(er_riktig=True).tekst, resten)

    def test_meldt_og_laert(self):
        """Lært og meldt: raden har ingen fasit (FR-31), så spørsmålet står i boksen med merknaden."""
        okt = self._forsok({1, 2, 3, 4})
        s5 = self._sporsmal(okt, 5)
        Feilbankrad.objects.filter(sporsmal=s5).update(laert_tidspunkt=timezone.now())
        meld_sporsmal(s5)
        resten, boks = self._del(okt)
        self.assertIn("Se fasit for feil svar (1)</summary>", boks)
        self.assertIn(f"Begrunnelse: <span>{s5.begrunnelse}</span>", boks)
        self.assertIn("så fasiten kan være feil", boks)
        self.assertNotIn(s5.begrunnelse, resten)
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
        forsok = self._forsok(set())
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
                    self.assertNotIn("Se fasit for feil svar", html)
                    self.assertNotIn("begrunnelse", svar.context)
                    self.assertNotIn("er_riktig", svar.context)
                    for alternativ in svar.context["alternativer"]:
                        self.assertEqual(set(alternativ), {"id", "tekst"})

    def test_sprak(self):
        Quiz.objects.filter(pk=self.quiz.pk).update(sprak="en")
        okt = self._forsok({1, 2, 3, 4})
        s5 = self._sporsmal(okt, 5)
        _, boks = self._del(okt)
        riktig = s5.alternativer.get(er_riktig=True).tekst
        self.assertIn(f'<strong lang="en">5. {s5.tekst}</strong>', boks)
        self.assertIn(f'Riktig svar: <span lang="en">{riktig}</span>', boks)
        self.assertIn(f'Begrunnelse: <span lang="en">{s5.begrunnelse}</span>', boks)


class RiktigeSvarTest(VisRiktigeSvarTestCase):
    """«Vis riktige svar»: spørsmålene som ble besvart riktig, med begrunnelse (brukertest 6.5, F2)."""

    def _riktig(self, sporsmal):
        return sporsmal.alternativer.get(er_riktig=True).tekst

    def test_s11_med_feil_gir_to_bokser(self):
        okt = self._forsok({1, 2})
        html = self._resultat(okt)[1]
        resten, riktige = del_riktigboks(html)
        _, feil = del_fasitboks(html)
        self.assertIn("Vis riktige svar (2)</summary>", riktige)
        self.assertIn("Se fasit for feil svar (3)</summary>", feil)
        self.assertIn('data-boks="riktige"', riktige.split(">", 1)[0])
        for nr in (1, 2):
            s = self._sporsmal(okt, nr)
            self.assertIn(f"<strong>{nr}. {s.tekst}</strong>", riktige)
            self.assertIn(
                f"Ditt svar var riktig: <span>{self._riktig(s)}</span>", riktige
            )
            self.assertIn(f"Begrunnelse: <span>{s.begrunnelse}</span>", riktige)
            self.assertNotIn(s.begrunnelse, resten)
            self.assertNotIn(s.begrunnelse, feil)
        for nr in (3, 4, 5):
            self.assertNotIn(f"{nr}. {self._sporsmal(okt, nr).tekst}", riktige)
        # «Vis riktige svar» står før «Se fasit for feil svar», og begge før knappene.
        self.assertLess(
            html.index("Vis riktige svar ("), html.index("Se fasit for feil svar (")
        )
        self.assertLess(
            html.index("Se fasit for feil svar ("), html.index(">Tilbake til notatet<")
        )

    def test_alt_feil_gir_ingen_riktigboks(self):
        _, riktige = del_riktigboks(self._resultat(self._forsok(set()))[1])
        self.assertIsNone(riktige)

    def test_alt_riktig_gir_bare_riktigboks(self):
        html = self._resultat(self._forsok({1, 2, 3, 4, 5}))[1]
        _, riktige = del_riktigboks(html)
        _, feil = del_fasitboks(html)
        self.assertIn("Vis riktige svar (5)</summary>", riktige)
        self.assertEqual(riktige.count("Begrunnelse:"), 5)
        self.assertIsNone(feil)

    def test_oving(self):
        aapne = self._rader(2, 0)
        self._sett_k(aapne[0], 1)
        _, okt = self._start()
        self._svar_med(okt, lambda s: s.pk == aapne[0].pk)
        lever_okt(okt)
        _, riktige = del_riktigboks(self._resultat(okt)[1])
        self.assertIn("Vis riktige svar (1)</summary>", riktige)
        self.assertIn(aapne[0].begrunnelse, riktige)
        self.assertNotIn(aapne[1].tekst, riktige)

    def test_meldt(self):
        okt = self._forsok({1, 2, 3, 4})
        s1 = self._sporsmal(okt, 1)
        meld_sporsmal(s1)
        _, riktige = del_riktigboks(self._resultat(okt)[1])
        self.assertIn(f"Begrunnelse: <span>{s1.begrunnelse}</span>", riktige)
        self.assertEqual(
            riktige.count(
                "Du har meldt spørsmålet som feil eller uklart,"
                " så begrunnelsen kan være feil."
            ),
            1,
        )

    def test_sprak(self):
        Quiz.objects.filter(pk=self.quiz.pk).update(sprak="en")
        okt = self._forsok({1, 2, 3, 4})
        s1 = self._sporsmal(okt, 1)
        _, riktige = del_riktigboks(self._resultat(okt)[1])
        self.assertIn(f'<strong lang="en">1. {s1.tekst}</strong>', riktige)
        self.assertIn(
            f'Ditt svar var riktig: <span lang="en">{self._riktig(s1)}</span>', riktige
        )

    def test_hjelperen_ser_en_apen_riktigboks(self):
        with self.assertRaises(AssertionError):
            del_riktigboks(
                '<details class="fasitboks mt-6" data-boks="riktige" open>'
                "<summary>x</summary></details>"
            )
