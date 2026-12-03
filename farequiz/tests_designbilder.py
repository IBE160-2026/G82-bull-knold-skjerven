"""Skjermbilder til designløkka (D1 i test_feedback_samlet.md).

Går gjennom de samme skjermbildene og tilstandene som `tests_axe.py`, med de
samme testdataene, men tar skjermbilder i stedet for å kjøre axe. Kjøres bare
når `DESIGNBILDER` peker på en mappe:

    DESIGNBILDER=<mappe> uv run python manage.py test farequiz.tests_designbilder --tag nettleser

For hver tilstand lagres helsidebilder ved bred skjerm (1920×1080), PC (1366×768), mobil (390×844),
smal skjerm (320×640) og 200 % zoom (683 px bred, samme oppsett som 200 % på
1366 px). `sjekk.json` sier om siden ruller sidelengs eller har elementer som
stikker ut av skjermen i hver størrelse. Testdatabasen er en egen database, så
den lokale databasen og brukerens egne emner påvirkes ikke.
"""

import json
import os
import re
from pathlib import Path
from unittest import SkipTest

from django.test import tag

# Modulen importeres, ikke klassen, så `AxeTest` ikke samles opp og kjøres her også.
from farequiz import tests_axe

STORRELSER = [
    # Bred skjerm, for å se hvordan navigasjonspanelet og innholdet fyller plassen (UI-løkka 3.12).
    ("bred", 1920, 1080),
    ("pc", 1366, 768),
    ("mobil", 390, 844),
    ("smal", 320, 640),
    ("zoom200", 683, 384),
]

_UTENFOR = """() => {
    const bredde = document.documentElement.clientWidth;
    const utenfor = [];
    for (const el of document.querySelectorAll("body *")) {
        const stil = getComputedStyle(el);
        if (stil.display === "none" || stil.visibility === "hidden") continue;
        const r = el.getBoundingClientRect();
        if (r.width > 1 && r.right > bredde + 1) {
            const klasse = typeof el.className === "string" ? el.className.split(" ").slice(0, 3).join(".") : "";
            utenfor.push(el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (klasse ? "." + klasse : ""));
        }
    }
    return {rulling: document.documentElement.scrollWidth > bredde, utenfor: utenfor.slice(0, 8)};
}"""


@tag("designbilder")
class Designbilder(tests_axe.AxeTest):
    """Arver tilstandene fra `AxeTest` og bytter axe-sjekken ut med skjermbilder."""

    @classmethod
    def setUpClass(cls):
        cls.ut = os.environ.get("DESIGNBILDER")
        if not cls.ut:
            raise SkipTest(
                "Sett DESIGNBILDER=<mappe> for å ta skjermbilder til designløkka."
            )
        Path(cls.ut).mkdir(parents=True, exist_ok=True)
        cls.funn = {}
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        sti = Path(cls.ut) / "sjekk.json"
        sti.write_text(
            json.dumps(cls.funn, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )

    def test_brudd_gir_feil_med_regel_selector_og_url(self):
        """Selvtesten for axe-sjekken gjelder ikke her, fordi `sjekk` tar bilder i stedet."""
        self.skipTest("Gjelder bare axe-sjekken.")

    def sjekk(self, tilstand):
        """Tar bilder av siden slik den er nå, i alle størrelsene, og noterer rulling og elementer utenfor."""
        navn = re.sub(
            r"[^a-z0-9]+",
            "-",
            tilstand.lower().replace("å", "a").replace("ø", "o").replace("æ", "ae"),
        ).strip("-")
        opprinnelig = self.side.viewport_size
        resultat = {}
        for storrelse, bredde, hoyde in STORRELSER:
            self.side.set_viewport_size({"width": bredde, "height": hoyde})
            self.side.wait_for_timeout(150)
            self.side.screenshot(
                path=str(Path(self.ut) / f"{navn}--{storrelse}.png"), full_page=True
            )
            resultat[storrelse] = self.side.evaluate(_UTENFOR)
        if opprinnelig:
            self.side.set_viewport_size(opprinnelig)
        type(self).funn[tilstand] = resultat
