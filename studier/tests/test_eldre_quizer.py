"""S7: «Vis eldre quizer» når notatet har mer enn tre quizer (brukertest 6.5, F5)."""

import re

from studier.tests.test_flere_quizer import FlereQuizerTestCase
from studier.views import QUIZER_SYNLIGE

BOKS = re.compile(
    r'<details class="fasitboks[^"]*" id="eldre-quizer"([^>]*)>(.*?)</details>',
    re.DOTALL,
)


class EldreQuizerTest(FlereQuizerTestCase):
    def _lag(self, antall):
        """`antall` quizer, den eldste først. Svaret er nyeste først."""
        quizer = [
            self._quiz("middels", 5, dager_siden=antall - i) for i in range(antall)
        ]
        return list(reversed(quizer))

    def _main(self):
        html = self._html()
        # Navigasjonspanelet før `main` lenker også til quizene.
        return html[html.index("<main") :], html

    def test_tre_er_grensen(self):
        self.assertEqual(QUIZER_SYNLIGE, 3)

    def test_tre_quizer_gir_ingen_boks(self):
        self._lag(3)
        main, html = self._main()
        self.assertEqual(len(self._kort(main)), 3)
        self.assertNotIn("Vis eldre quizer", html)
        self.assertNotIn("js/notat.js", html)

    def test_fem_quizer_gir_tre_kort_og_en_lukket_boks(self):
        nyest_forst = self._lag(5)
        main, html = self._main()
        treff = BOKS.search(main)
        self.assertIsNotNone(treff)
        attributter, innhold = treff.groups()
        self.assertNotIn("open", attributter)
        self.assertIn("Vis eldre quizer (2)</summary>", innhold)
        foran = main[: treff.start()]
        for quiz in nyest_forst[:3]:
            self.assertIn(f'id="quiz-{quiz.pk}"', foran)
            self.assertNotIn(f'id="quiz-{quiz.pk}"', innhold)
        for quiz in nyest_forst[3:]:
            self.assertIn(f'id="quiz-{quiz.pk}"', innhold)
            self.assertNotIn(f'id="quiz-{quiz.pk}"', foran)
        # «Lag ny quiz» og historikken kommer etter boksen.
        self.assertLess(treff.end(), main.index("Lag ny quiz"))
        self.assertLess(treff.end(), main.index('id="historikk-overskrift"'))
        self.assertIn("js/notat.js", html)

    def test_kortene_i_boksen_er_hele(self):
        nyest_forst = self._lag(4)
        innhold = BOKS.search(self._main()[0]).group(2)
        eldst = nyest_forst[-1]
        self.assertIn("Ta quiz", innhold)
        self.assertIn(f'action="/quizer/{eldst.pk}/start/"', innhold)
        self.assertIn(f'href="/quizer/{eldst.pk}/slett/"', innhold)
        self.assertIn("Laget av KI", innhold)

    def test_paabegynt_eldre_quiz_holder_boksen_lukket(self):
        eldst = self._lag(4)[-1]
        self.client.post(f"/quizer/{eldst.pk}/start/")
        attributter, innhold = BOKS.search(self._main()[0]).groups()
        self.assertNotIn("open", attributter)
        self.assertIn("Fortsett", innhold)
        self.assertIn("Påbegynt", innhold)

    def test_navigasjonspanelet_lenker_til_eldre_quizer(self):
        eldst = self._lag(4)[-1]
        _, html = self._main()
        self.assertIn(f'href="{self.notat_url}#quiz-{eldst.pk}"', html)
