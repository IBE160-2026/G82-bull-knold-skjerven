import ast
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase, override_settings

import ki

KI_MAPPE = Path(ki.__file__).resolve().parent
FORBUDTE_PAKKER = {"studier", "kontoer"}


class TestmodusTest(SimpleTestCase):
    @override_settings(TESTMODUS="0", ANTHROPIC_API_KEY="sk-ant-test")
    def test_testmodus_er_tvunget_i_tester(self):
        self.assertTrue(ki.er_testmodus())


@mock.patch.object(ki, "_tvunget", False)
class TestmodusUtenTvangTest(SimpleTestCase):
    @override_settings(TESTMODUS="", ANTHROPIC_API_KEY="")
    def test_uten_env_er_testmodus_pa(self):
        self.assertTrue(ki.er_testmodus())

    @override_settings(TESTMODUS="0", ANTHROPIC_API_KEY="   ")
    def test_nokkel_med_bare_mellomrom_regnes_som_manglende(self):
        self.assertTrue(ki.er_testmodus())

    def test_sanne_verdier_gir_testmodus_selv_med_nokkel(self):
        for verdi in ("1", "true", "yes", "on", "TRUE", "Yes", "oN", " on "):
            with (
                self.subTest(verdi=verdi),
                override_settings(TESTMODUS=verdi, ANTHROPIC_API_KEY="sk-ant"),
            ):
                self.assertTrue(ki.er_testmodus())

    def test_av_med_nokkel(self):
        for verdi in ("0", "", "false", "nei", "off"):
            with (
                self.subTest(verdi=verdi),
                override_settings(TESTMODUS=verdi, ANTHROPIC_API_KEY="sk-ant"),
            ):
                self.assertFalse(ki.er_testmodus())

    @override_settings(TESTMODUS="0", ANTHROPIC_API_KEY="sk-ant-test")
    def test_tving_testmodus_gjelder_uansett_miljo(self):
        self.assertFalse(ki.er_testmodus())
        ki.tving_testmodus()
        self.assertTrue(ki.er_testmodus())


class ForsinkelseTest(SimpleTestCase):
    """MAR-05/D6: testmodus venter i `generer`, så S8 kan følges, men aldri i tester og seed."""

    def test_tvunget_gir_0(self):
        ki.tving_testmodus()
        self.assertEqual(ki.testmodus_forsinkelse(), 0.0)

    def test_verdier_fra_innstillingen(self):
        with mock.patch("ki._tvunget", False):
            for verdi, ventet in [
                ("10", 10.0),
                ("2.5", 2.5),
                ("0", 0.0),
                ("-3", 0.0),
                ("999", 60.0),
                ("tull", 10.0),
                ("", 10.0),
            ]:
                with (
                    self.subTest(verdi=verdi),
                    override_settings(TESTMODUS_FORSINKELSE=verdi),
                ):
                    self.assertEqual(ki.testmodus_forsinkelse(), ventet)

    def test_generer_venter_i_testmodus_for_mock_svaret(self):
        innhold = ki.les_fil(
            Path(settings.BASE_DIR) / "testdokumenter" / "javascript-og-dom.txt"
        )
        with (
            mock.patch("ki._tvunget", False),
            override_settings(TESTMODUS="1", TESTMODUS_FORSINKELSE="10"),
            mock.patch("ki.generering.time.sleep") as sov,
        ):
            svar = ki.generer(innhold, "middels", 5, timeout=120)
        sov.assert_called_once_with(10.0)
        self.assertTrue(svar.tekst)

    def test_generer_venter_ikke_naar_testmodus_er_tvunget(self):
        ki.tving_testmodus()
        innhold = ki.les_fil(
            Path(settings.BASE_DIR) / "testdokumenter" / "javascript-og-dom.txt"
        )
        with mock.patch("ki.generering.time.sleep") as sov:
            ki.generer(innhold, "middels", 5, timeout=120)
        sov.assert_not_called()


class KiIsolasjonTest(SimpleTestCase):
    def test_ki_importerer_aldri_fra_studier_eller_kontoer(self):
        filer = sorted(KI_MAPPE.rglob("*.py"))
        self.assertTrue(filer)
        for fil in filer:
            tre = ast.parse(fil.read_text(encoding="utf-8"), filename=str(fil))
            for node in ast.walk(tre):
                if isinstance(node, ast.Import):
                    moduler = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    moduler = [node.module or ""]
                else:
                    continue
                for modul in moduler:
                    with self.subTest(fil=fil.name, modul=modul):
                        self.assertNotIn(modul.split(".")[0], FORBUDTE_PAKKER)
