"""Tester for `ki.oppsummer`: forespørselen, sjekken, feilkodene og testmodus (FR-36, AD-11, AD-12)."""

import hashlib
import json
import socket
from pathlib import Path
from unittest import mock

import anthropic
from django.conf import settings
from django.test import SimpleTestCase, override_settings

import ki
from ki import (
    OPPSUMMERING_VERSJON,
    Innhold,
    KIFeil,
    SammendragUtkast,
    generering,
    les_fil,
    oppsummer,
    oppsummering,
)
from ki.tests_generering import (
    _FORESPORSEL,
    FalskKlient,
    modellsvar,
    statusfeil,
)

TESTDOKUMENTER = Path(settings.BASE_DIR) / "testdokumenter"


def gyldig(**ekstra):
    return {
        "sprak": "nb",
        "sammendrag": ["Første avsnitt.", "Andre avsnitt.", "Tredje avsnitt."],
        "begreper": [
            {"begrep": f"Begrep {nr}", "forklaring": f"Forklaring {nr}."}
            for nr in range(1, 6)
        ],
        **ekstra,
    }


def innhold(type="txt", data="Et notat om HTML og semantikk."):
    return Innhold("a" * 64, type, data)


@mock.patch.object(ki, "_tvunget", False)
@override_settings(
    TESTMODUS="0", ANTHROPIC_API_KEY="sk-ant-test", KI_MODELL="claude-test-modell"
)
class ModellOppsummeringTest(SimpleTestCase):
    def kjor(self, klient, innhold_=None, timeout=120):
        with mock.patch.object(generering, "_klient", return_value=klient) as lag:
            utkast = oppsummer(innhold_ or innhold(), timeout=timeout)
        lag.assert_called_once_with(timeout)
        return utkast

    def assertKIFeil(self, kode, feil=None, svar=None):
        with self.assertRaises(KIFeil) as fanget:
            self.kjor(FalskKlient(svar=svar, feil=feil))
        self.assertEqual(fanget.exception.kode, kode)

    def test_kallet_har_modell_skjema_effort_og_fallback(self):
        klient = FalskKlient(svar=modellsvar(json.dumps(gyldig())))
        self.kjor(klient)
        kall = klient.kall
        self.assertEqual(kall["model"], "claude-test-modell")
        self.assertEqual(kall["system"], oppsummering.SYSTEMPROMPT)
        self.assertEqual(kall["max_tokens"], oppsummering.MAKS_TOKENS)
        self.assertEqual(kall["output_config"]["effort"], generering.EFFORT)
        self.assertEqual(kall["output_config"]["format"]["type"], "json_schema")
        skjema = kall["output_config"]["format"]["schema"]
        self.assertEqual(set(skjema["required"]), {"sprak", "sammendrag", "begreper"})
        self.assertEqual(
            set(skjema["properties"]["begreper"]["items"]["required"]),
            {"begrep", "forklaring"},
        )
        self.assertEqual(kall["betas"], [generering.FALLBACK_BETA])
        self.assertEqual(kall["fallbacks"], "default")
        blokker = kall["messages"][0]["content"]
        self.assertEqual(
            blokker[0],
            {
                "type": "text",
                "text": "<notat>\nEt notat om HTML og semantikk.\n</notat>",
            },
        )
        self.assertEqual(blokker[-1]["text"], oppsummering.OPPGAVE)

    def test_pdf_sendes_som_dokumentblokk(self):
        klient = FalskKlient(svar=modellsvar(json.dumps(gyldig())))
        self.kjor(klient, innhold_=innhold(type="pdf", data=b"%PDF-1.7 test"))
        dokument = klient.kall["messages"][0]["content"][0]
        self.assertEqual(dokument["type"], "document")
        self.assertEqual(dokument["source"]["data"], "JVBERi0xLjcgdGVzdA==")

    def test_gyldig_svar_gir_utkast_med_modell_og_versjon(self):
        utkast = self.kjor(
            FalskKlient(
                svar=modellsvar(json.dumps(gyldig(sprak="en")), model="claude-x-5")
            )
        )
        self.assertIsInstance(utkast, SammendragUtkast)
        self.assertEqual(utkast.sprak, "en")
        self.assertEqual(len(utkast.avsnitt), 3)
        self.assertEqual(utkast.begreper[0].begrep, "Begrep 1")
        self.assertEqual(utkast.modell, "claude-x-5")
        self.assertEqual(utkast.prompt_versjon, OPPSUMMERING_VERSJON)
        self.assertIs(utkast.testmodus, False)

    def test_like_begreper_og_tomme_avsnitt_tas_bort_og_for_mange_kuttes(self):
        data = gyldig(
            sammendrag=["  ", "Ett.", ""],
            begreper=[{"begrep": "HTML", "forklaring": "A."}]
            + [{"begrep": " html ", "forklaring": "B."}]
            + [{"begrep": f"B{nr}", "forklaring": "C."} for nr in range(20)],
        )
        utkast = self.kjor(FalskKlient(svar=modellsvar(json.dumps(data))))
        self.assertEqual(utkast.avsnitt, ("Ett.",))
        self.assertEqual(len(utkast.begreper), oppsummering.MAKS_BEGREPER)
        self.assertEqual([b.begrep for b in utkast.begreper[:2]], ["HTML", "B0"])

    def test_ugyldig_svar_gir_format(self):
        for tekst in (
            "ikke json",
            "[1]",
            json.dumps(gyldig(sprak="")),
            json.dumps(gyldig(sammendrag=[])),
            json.dumps(gyldig(sammendrag="tekst")),
            json.dumps(gyldig(begreper=[])),
            json.dumps(gyldig(begreper=[{"begrep": "A"}])),
            json.dumps(gyldig(begreper=["A"])),
        ):
            with self.subTest(tekst=tekst[:40]):
                self.assertKIFeil("format", svar=modellsvar(tekst))

    def test_ugyldig_sprak_blir_nb_og_gyldig_beholdes(self):
        for sprak, forventet in (
            ("en", "en"),
            ("nb-NO", "nb-NO"),
            ("zh-Hant-TW", "zh-Hant-TW"),
            ('en" onload="x', "nb"),
            ("norsk bokmål", "nb"),
            ("e", "nb"),
            ("en-" + "a" * 8 + "-b" * 20, "nb"),
        ):
            with self.subTest(sprak=sprak):
                utkast = self.kjor(
                    FalskKlient(svar=modellsvar(json.dumps(gyldig(sprak=sprak))))
                )
                self.assertEqual(utkast.sprak, forventet)

    def test_linjeskift_inni_et_avsnitt_slas_sammen(self):
        data = gyldig(sammendrag=["Første del.\n\nAndre  del.\nTredje."])
        utkast = self.kjor(FalskKlient(svar=modellsvar(json.dumps(data))))
        self.assertEqual(utkast.avsnitt, ("Første del. Andre del. Tredje.",))

    def test_tomme_begreper_tas_bort_og_bare_tomme_gir_format(self):
        data = gyldig(
            begreper=[
                {"begrep": " ", "forklaring": "X."},
                {"begrep": "DOM", "forklaring": ""},
                {"begrep": "HTML", "forklaring": "Språket."},
            ]
        )
        utkast = self.kjor(FalskKlient(svar=modellsvar(json.dumps(data))))
        self.assertEqual([b.begrep for b in utkast.begreper], ["HTML"])
        tomme = gyldig(begreper=[{"begrep": "", "forklaring": " "}])
        self.assertKIFeil("format", svar=modellsvar(json.dumps(tomme)))

    def test_opptil_6_avsnitt_og_15_begreper_de_forste_beholdes(self):
        data = gyldig(
            sammendrag=[f"Avsnitt {nr}." for nr in range(1, 10)],
            begreper=[{"begrep": f"B{nr}", "forklaring": "F."} for nr in range(1, 20)],
        )
        utkast = self.kjor(FalskKlient(svar=modellsvar(json.dumps(data))))
        self.assertEqual(len(utkast.avsnitt), 6)
        self.assertEqual(utkast.avsnitt[-1], "Avsnitt 6.")
        self.assertEqual(len(utkast.begreper), 15)
        self.assertEqual(utkast.begreper[-1].begrep, "B15")

    def test_for_lite_tekst_gir_for_lite_innhold_for_kallet(self):
        with (
            mock.patch.object(generering, "_klient") as klient,
            self.assertRaises(KIFeil) as fanget,
        ):
            oppsummer(innhold(data="Kort notat."), 120)
        self.assertEqual(fanget.exception.kode, "for_lite_innhold")
        klient.assert_not_called()

    def test_avkuttet_svar_gir_format(self):
        self.assertKIFeil(
            "format",
            svar=modellsvar(json.dumps(gyldig()), stop_reason="max_tokens"),
        )

    def test_feilkodene_er_de_samme_som_for_quiz(self):
        self.assertKIFeil("api_nokkel", statusfeil(anthropic.AuthenticationError, 401))
        self.assertKIFeil("for_stor", statusfeil(anthropic.ContentTooLargeError, 413))
        self.assertKIFeil(
            "for_stor",
            statusfeil(anthropic.BadRequestError, 400, "prompt is too long"),
        )
        self.assertKIFeil("api_feil", statusfeil(anthropic.BadRequestError, 400, "x"))
        self.assertKIFeil("timeout", anthropic.APITimeoutError(request=_FORESPORSEL))
        self.assertKIFeil("api_feil", statusfeil(anthropic.InternalServerError, 500))
        self.assertKIFeil("api_feil", svar=modellsvar("", stop_reason="refusal"))


class TestmodusOppsummeringTest(SimpleTestCase):
    """`manage.py test` tvinger testmodus på (AD-12)."""

    def test_lager_aldri_klient_og_gjor_ingen_nettverkskall(self):
        with (
            mock.patch.object(generering, "_klient") as klient,
            mock.patch.object(
                socket.socket, "connect", side_effect=AssertionError("nettverkskall")
            ),
        ):
            utkast = oppsummer(les_fil(TESTDOKUMENTER / "javascript-og-dom.txt"), 120)
        klient.assert_not_called()
        self.assertIs(utkast.testmodus, True)
        self.assertEqual(utkast.modell, oppsummering.TESTMODUS_MODELL)
        self.assertEqual(utkast.prompt_versjon, OPPSUMMERING_VERSJON)

    def test_likt_hver_gang_fra_teksten_og_engelsk_gir_en(self):
        tekst = les_fil(TESTDOKUMENTER / "javascript-og-dom.txt")
        forste, andre = oppsummer(tekst, 120), oppsummer(tekst, 120)
        self.assertEqual(forste, andre)
        self.assertEqual(forste.sprak, "en")
        self.assertTrue(forste.avsnitt[0].startswith("JavaScript and the DOM"))
        self.assertGreaterEqual(len(forste.begreper), 5)
        for begrep in forste.begreper:
            self.assertIn(begrep.begrep.casefold(), begrep.forklaring.casefold())

    def test_alle_testdokumentene_gir_sammendrag(self):
        for navn in (
            "html-struktur-og-semantikk.pdf",
            "universell-utforming.docx",
            "javascript-og-dom.txt",
        ):
            with self.subTest(navn=navn):
                utkast = oppsummer(les_fil(TESTDOKUMENTER / navn), 120)
                self.assertTrue(1 <= len(utkast.avsnitt) <= 3)
                self.assertTrue(utkast.begreper)

    def test_norsk_notat_gir_nb(self):
        utkast = oppsummer(
            les_fil(TESTDOKUMENTER / "universell-utforming.docx"), timeout=120
        )
        self.assertEqual(utkast.sprak, "nb")

    def test_pdf_uten_tekst_gir_kort_merket_sammendrag(self):
        utkast = oppsummer(innhold(type="pdf", data=b"%PDF-1.4\n" + b"x" * 100), 120)
        self.assertEqual(utkast.avsnitt, (oppsummering.TESTMODUS_INGEN_TEKST,))
        self.assertEqual(utkast.begreper[0].begrep, "Testmodus")
        self.assertIs(utkast.testmodus, True)

    def test_for_lite_tekst_gir_for_lite_innhold_uten_a_vente(self):
        for data in ("Kort.", "   ", "a  b\n\n c"):
            with (
                self.subTest(data=data),
                mock.patch.object(oppsummering.time, "sleep") as sov,
                self.assertRaises(KIFeil) as fanget,
            ):
                oppsummer(innhold(data=data), 120)
            self.assertEqual(fanget.exception.kode, "for_lite_innhold")
            sov.assert_not_called()

    def test_tekst_uten_setningsslutt_bruker_linjene(self):
        linjer = "Overskrift om HTML\nElementer og Attributter i HTML\n" + "ord " * 200
        utkast = oppsummer(innhold(data=linjer), 120)
        self.assertNotEqual(utkast.avsnitt, (oppsummering.TESTMODUS_INGEN_TEKST,))
        self.assertIn("Overskrift om HTML", utkast.avsnitt[0])
        self.assertTrue(utkast.avsnitt[-1].endswith(" …"))
        self.assertLessEqual(len(utkast.avsnitt[-1]), 302)

    def test_tvunget_testmodus_venter_ikke(self):
        with mock.patch.object(oppsummering.time, "sleep") as sov:
            oppsummer(innhold(), 120)
        sov.assert_not_called()

    @mock.patch.object(ki, "_tvunget", False)
    @override_settings(TESTMODUS="1", TESTMODUS_FORSINKELSE="10")
    def test_forsinkelsen_er_hoyst_tre_sekunder(self):
        with mock.patch.object(oppsummering.time, "sleep") as sov:
            oppsummer(innhold(), 120)
        sov.assert_called_once_with(oppsummering.MAKS_FORSINKELSE)

    @mock.patch.object(ki, "_tvunget", False)
    @override_settings(TESTMODUS="1", TESTMODUS_FORSINKELSE="1")
    def test_kortere_forsinkelse_brukes_som_den_er(self):
        with mock.patch.object(oppsummering.time, "sleep") as sov:
            oppsummer(innhold(), 120)
        sov.assert_called_once_with(1.0)


# Fingeravtrykket av sammendragsprompten for hver OPPSUMMERING_VERSJON (AD-11).
LASTE_FINGERAVTRYKK = {
    "1": "8bc2792eb57f35d11c047ff4e34e35115e9d1305496a4b3f29dd5152bcbdf65c",
}


def prompt_fingeravtrykk():
    deler = [
        oppsummering.SYSTEMPROMPT,
        json.dumps(oppsummering.SKJEMA, sort_keys=True),
        generering.EFFORT,
        json.dumps(
            oppsummering.brukertur(Innhold("", "txt", "X")),
            sort_keys=True,
            ensure_ascii=False,
        ),
    ]
    return hashlib.sha256("\0".join(deler).encode("utf-8")).hexdigest()


class OppsummeringVersjonTest(SimpleTestCase):
    def test_prompten_er_last_til_versjonen(self):
        faktisk = prompt_fingeravtrykk()
        self.assertEqual(
            faktisk,
            LASTE_FINGERAVTRYKK.get(OPPSUMMERING_VERSJON),
            "SYSTEMPROMPT, SKJEMA, EFFORT eller brukerturen for sammendraget er "
            "endret uten ny OPPSUMMERING_VERSJON. Øk den i ki/oppsummering.py og legg "
            f'"<ny versjon>": "{faktisk}" i LASTE_FINGERAVTRYKK i denne testen.',
        )
