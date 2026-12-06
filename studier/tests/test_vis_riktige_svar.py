"""Tester for «Vis riktige svar» på S11 og S12-resultatet (FR-35, AD-20), én per rad i I/O-matrisen i spec-vis-riktige-svar."""

from django.utils import timezone

from studier.models import Feilbankrad, Okt, Quiz, Sporsmal, Svar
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
        self.assertIn("Vis riktige svar (3)</summary>", boks)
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
        self.assertIn("Vis riktige svar (1)</summary>", boks)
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
