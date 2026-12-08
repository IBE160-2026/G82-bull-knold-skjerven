"""axe-core mot skjermbildene i tilstandene fra EXPERIENCE.md (SM-7, NFR-1, NFR-2).

Kjøres bare med `uv run python manage.py test --tag nettleser`, og krever
Chromium fra `uv run playwright install chromium`. axe-core kommer fra
`axe-playwright-python` (dev-avhengighet), så testen gjør ingen nettverkskall
utenom den lokale testserveren. Resultatet står i
`_bmad-output/implementation-artifacts/sluttkontroll-6-3.md`.
"""

import importlib.util
import io
import os
import shutil
import sys
import tempfile
import zipfile
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings, tag
from django.utils import timezone

from farequiz import feilmeldinger
from kontoer import testbruker
from studier.models import (
    Alternativ,
    Emne,
    Feilkode,
    Genereringsjobb,
    Jobbstatus,
    Notat,
    Okt,
    Oktstatus,
    Okttype,
    Sammendrag,
    Sammendragstatus,
    Svar,
)
from studier.services.emner import opprett_emne
from studier.services.generering import generer_synkront
from studier.services.okter import lagre_svar, lever_okt, start_eller_fortsett_okt
from studier.services.zip import last_opp_zip

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # Uten dev-avhengighetene, for eksempel med requirements.txt.
    sync_playwright = None

AXE_TAGGER = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
PASSORD = "hemmelig-passord"

HTML = "html-struktur-og-semantikk.pdf"
DOCX = "universell-utforming.docx"
TXT = "javascript-og-dom.txt"


def _axe_skript():
    """axe.min.js fra `axe-playwright-python`. Bare filen leses, pakken importeres ikke."""
    pakke = importlib.util.find_spec("axe_playwright_python")
    if pakke is None:
        raise RuntimeError("axe-playwright-python er ikke installert. Kjør `uv sync`.")
    return (Path(pakke.origin).parent / "axe.min.js").read_text(encoding="utf-8")


@tag("nettleser")
class AxeTest(StaticLiveServerTestCase):
    """Én test per skjermbilde og tilstand. Feiler med regel, selector og URL."""

    versjoner = {}

    @classmethod
    def setUpClass(cls):
        if sync_playwright is None:
            raise RuntimeError("Playwright er ikke installert. Kjør `uv sync`.")
        cls.axe = _axe_skript()
        cls._media = tempfile.mkdtemp()
        cls._innstillinger = override_settings(MEDIA_ROOT=cls._media)
        cls._innstillinger.enable()
        # Playwrights synkrone API har en hendelsesløkke i testtråden, og da nekter
        # Django ORM-kall der. Testene kaller ORM-en mellom nettleserkallene.
        cls._async_unsafe = os.environ.get("DJANGO_ALLOW_ASYNC_UNSAFE")
        os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
        cls._playwright = sync_playwright().start()
        try:
            cls.nettleser = cls._playwright.chromium.launch()
        except Exception:
            # Typisk mangler Chromium: `uv run playwright install chromium`.
            cls._playwright.stop()
            cls._rydd()
            raise
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        cls.nettleser.close()
        cls._playwright.stop()
        super().tearDownClass()
        cls._rydd()
        if cls.versjoner:
            versjoner = ", ".join(f"{k} {v}" for k, v in cls.versjoner.items())
            sys.stderr.write(f"\naxe-testen kjørte med {versjoner}.\n")

    @classmethod
    def _rydd(cls):
        if cls._async_unsafe is None:
            os.environ.pop("DJANGO_ALLOW_ASYNC_UNSAFE", None)
        else:
            os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = cls._async_unsafe
        cls._innstillinger.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    def setUp(self):
        super().setUp()
        self.kontekst = self.nettleser.new_context(locale="nb-NO")
        self.side = self.kontekst.new_page()

    def tearDown(self):
        self.kontekst.close()
        super().tearDown()

    # Hjelpere

    def gaa_til(self, sti):
        self.side.goto(self.live_server_url + sti)

    def sjekk(self, tilstand):
        """Kjører axe på siden slik den er nå, og feiler med hvert brudd.

        Kartet bak siden er et bakgrunnsbilde, og over et bilde kan ikke axe
        regne ut kontrasten (resultatet blir «incomplete»). Kartet er dekorativt
        og tas bort før axe kjører, så kontrasten måles mot sidefargen. Linjene
        i kartet er sjekket for seg (se sluttkontroll-6-3.md).
        """
        self.side.add_style_tag(
            content=".kart-bakgrunn { background-image: none !important; }"
        )
        self.side.add_script_tag(content=self.axe)
        resultat = self.side.evaluate(
            """tagger => axe.run(document, {
                runOnly: {type: "tag", values: tagger},
                resultTypes: ["violations"],
            })""",
            AXE_TAGGER,
        )
        type(self).versjoner = {
            "axe-core": resultat["testEngine"]["version"],
            "Chromium": self.nettleser.version,
        }
        brudd = resultat["violations"]
        if not brudd:
            return
        antall = sum(len(regel["nodes"]) for regel in brudd)
        linjer = [f"{tilstand}: {antall} axe-brudd på {self.side.url}"]
        for regel in brudd:
            for node in regel["nodes"]:
                selector = " ".join(str(del_) for del_ in node["target"])
                sammendrag = (node.get("failureSummary") or "").replace("\n", " ")
                linjer.append(
                    f"- {regel['id']} ({regel['impact']}) {selector}: {sammendrag}"
                )
        self.fail("\n".join(linjer))

    def bruker(self, epost="ny@eks.no", godtatt=True):
        bruker = get_user_model().objects.create_user(epost, PASSORD)
        if godtatt:
            bruker.vilkar_godtatt = timezone.now()
            bruker.save(update_fields=["vilkar_godtatt"])
        return bruker

    def logg_inn(self, bruker):
        """Sesjonen fra testklienten legges i nettleseren, så innloggingen ikke tar tid."""
        self.client.force_login(bruker)
        informasjonskapsel = self.client.cookies[settings.SESSION_COOKIE_NAME]
        self.kontekst.add_cookies(
            [
                {
                    "name": settings.SESSION_COOKIE_NAME,
                    "value": informasjonskapsel.value,
                    "url": self.live_server_url,
                }
            ]
        )

    def seed(self, logg_inn=True):
        """Testbrukerens data fra `seed_testdata`, med mock-svarene i ki/mock/."""
        call_command("seed_testdata", stdout=StringIO())
        bruker = get_user_model().objects.get(email=testbruker.EPOST)
        if logg_inn:
            self.logg_inn(bruker)
        return bruker

    def notat(self, navn):
        return Notat.objects.get(emne__navn="Webutvikling", originalnavn=navn)

    def emne_uten_notater(self):
        bruker = self.bruker()
        self.logg_inn(bruker)
        return opprett_emne(bruker, "Databaser")

    def pabegynt_forsok(self):
        return Okt.objects.get(
            notat=self.notat(HTML), type=Okttype.FORSOK, status=Oktstatus.PABEGYNT
        )

    # S1, S1b og S2

    def test_s1_tom(self):
        self.gaa_til("/logg-inn/")
        self.sjekk("S1 tom")

    def test_s1_feil_innlogging(self):
        self.bruker("ola@eks.no")
        self.gaa_til("/logg-inn/")
        self.side.fill("#epost", "ola@eks.no")
        self.side.fill("#passord", "feil-passord")
        self.side.locator("main form button[type=submit]").click()
        self.side.wait_for_selector("#feil-innlogging")
        self.sjekk("S1 feil innlogging")
        # MAR-07: feilmeldingen får fokus, så skjermlesere leser den opp.
        self.assertEqual(
            self.side.evaluate("document.activeElement.id"), "feil-innlogging"
        )

    def test_s1_okt_utlopt(self):
        self.gaa_til("/logg-inn/?next=/emner/1/")
        self.side.wait_for_selector("main [role=status]")
        self.sjekk("S1 økt utløpt")

    def test_s1b_vilkar(self):
        self.logg_inn(self.bruker(godtatt=False))
        self.gaa_til("/")
        self.assertIn("/vilkar/", self.side.url)
        self.sjekk("S1b")

    def test_s2_tom(self):
        self.gaa_til("/registrer/")
        self.sjekk("S2 tom")

    def test_s2_feil(self):
        self.gaa_til("/registrer/")
        self.side.fill("#epost", "ny@eks.no")
        self.side.fill("#passord", "kort")
        self.side.locator("main form button[type=submit]").click()
        self.side.wait_for_selector("[aria-invalid=true]")
        self.sjekk("S2 feil")

    # S3 og S4

    def test_s3_ny_bruker(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/")
        self.sjekk("S3 ny bruker")

    def test_s3_testbrukeren(self):
        self.seed()
        self.gaa_til("/")
        self.sjekk("S3 testbrukeren")

    def test_s4_uten_notater(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/")
        self.sjekk("S4 uten notater")

    def test_s4_med_notater(self):
        self.seed()
        emne = Emne.objects.get(navn="Webutvikling")
        self.gaa_til(f"/emner/{emne.pk}/")
        self.sjekk("S4 med notater")

    def test_s4_feil_navn(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/")
        self.side.locator("details summary").filter(has_text="Endre emnenavn").click()
        self.side.fill("#id_navn", "")
        self.side.get_by_role("button", name="Lagre navn").click()
        self.side.wait_for_selector("#feil-endre-navn")
        self.sjekk("S4 tomt navn")

    # S5, S6, S6b og S6c

    def test_s5_forste_opplasting(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/")
        self.sjekk("S5")

    def test_s6_tom(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        self.sjekk("S6 tom")

    def _last_opp(self, navn, innhold):
        self.side.set_input_files(
            "#id_fil",
            files=[
                {
                    "name": navn,
                    "mimeType": "application/octet-stream",
                    "buffer": innhold,
                }
            ],
        )
        self.side.locator("#opplasting-knapp").click()

    def test_s6_avvist_fil_i_nettleseren(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        self._last_opp("program.exe", b"MZ")
        self.side.wait_for_selector("#feil-fil")
        self.sjekk("S6 avvist fil (nettleseren)")

    def _liten_zip(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as arkiv:
            arkiv.writestr("html.txt", "Et notat om HTML. " * 20)
        return buffer.getvalue()

    def test_s6_zip_over_grensen_avvises_i_nettleseren(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        self.side.evaluate(
            "document.getElementById('opplasting').dataset.maksZip = '10'"
        )
        self._last_opp("notater.zip", self._liten_zip())
        self.side.wait_for_selector("#feil-fil")
        self.assertEqual(
            self.side.text_content("#feil-fil"), feilmeldinger.ZIP_FOR_STOR
        )
        self.assertFalse(Notat.objects.exists())

    def test_s6_zip_over_filgrensen_godtas_i_nettleseren(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        # Over grensen for én fil, men under grensen for en ZIP.
        self.side.evaluate("document.getElementById('opplasting').dataset.maks = '10'")
        self.side.route("**/steg/", lambda route: None)
        self._last_opp("notater.zip", self._liten_zip())
        self.side.wait_for_url("**/zip/*/")
        self.assertEqual(self.side.locator("#feil-fil").count(), 0)
        self.assertTrue(Notat.objects.filter(emne=emne).exists())

    def test_s6_bilde_og_pptx_godtas_i_nettleseren(self):
        # spec-pptx-og-bilder: skriptet slipper gjennom de nye endelsene.
        from ki.filfabrikk import lag_bilde, lag_pptx

        emne = self.emne_uten_notater()
        for navn, innhold in (
            ("tavle.png", lag_bilde(40, 30)),
            ("tavle.jpg", lag_bilde(40, 30, format="JPEG")),
            ("mobil.jpeg", lag_bilde(40, 30, format="JPEG")),
            ("forelesning.pptx", lag_pptx([("HTML", ["Elementer og attributter."])])),
        ):
            with self.subTest(navn=navn):
                self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
                self._last_opp(navn, innhold)
                self.side.wait_for_url("**/notater/*/")
                self.assertTrue(Notat.objects.filter(originalnavn=navn).exists())

    def test_s6_avvist_fil_paa_serveren(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        self._last_opp("notat.pdf", b"ikke en pdf")
        self.side.wait_for_selector("#feil-fil")
        self.assertFalse(Notat.objects.exists())
        self.sjekk("S6 avvist fil (serveren)")

    def test_s6b_opplasting_pagar(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        # Svaret holdes tilbake, så siden blir stående i S6b.
        self.side.route("**/last-opp/", lambda route: None)
        self._last_opp("notat.txt", b"Et notat om HTML. " * 20)
        self.side.wait_for_selector("#opplasting-fremdrift", state="visible")
        self.sjekk("S6b")

    def test_s6c_opplasting_avbrutt(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        self.side.route("**/last-opp/", lambda route: route.abort())
        self._last_opp("notat.txt", b"Et notat om HTML. " * 20)
        self.side.wait_for_selector("#opplasting-avbrutt", state="visible")
        self.sjekk("S6c")

    # S7 og S8

    def test_s7_uten_quiz(self):
        self.seed()
        self.gaa_til(f"/notater/{self.notat(TXT).pk}/")
        self.sjekk("S7 uten quiz")

    def test_s7_med_quizer_og_pabegynt(self):
        self.seed()
        self.gaa_til(f"/notater/{self.notat(HTML).pk}/")
        self.side.wait_for_selector("text=Påbegynt")
        self.sjekk("S7 med quizer og påbegynt forsøk")

    def test_s7_eldre_quizer_apne(self):
        """Brukertest 6.5, F5: over tre quizer gir «Vis eldre quizer», som åpnes med Enter."""
        self.seed()
        notat = self.notat(HTML)
        while notat.quizer.count() <= 3:
            generer_synkront(notat, "lett", 5)
        self.gaa_til(f"/notater/{notat.pk}/")
        boks = self.side.locator("#eldre-quizer")
        self.assertFalse(boks.evaluate("b => b.open"))
        boks.locator("summary").focus()
        self.side.keyboard.press("Enter")
        boks.locator("ul").wait_for(state="visible")
        self.side.evaluate("window.scrollTo(0, 0)")
        self.sjekk("S7 med eldre quizer åpne")
        # En lenke til en quiz i boksen (som fra navigasjonspanelet) åpner den.
        eldst = boks.locator("h3").last.get_attribute("id")
        self.side.reload()
        self.assertFalse(boks.evaluate("b => b.open"))
        self.gaa_til(f"/notater/{notat.pk}/#{eldst}")
        self.side.wait_for_function("document.getElementById('eldre-quizer').open")

    # Kortet «Sammendrag og begreper» på S7 (FR-36)

    def _sammendrag(self, **felt):
        self.seed()
        notat = self.notat(TXT)
        Sammendrag.objects.filter(notat=notat).update(**felt)
        return notat

    def test_s7_sammendrag_lager(self):
        notat = self._sammendrag(status=Sammendragstatus.VENTER)
        # Steget holdes tilbake, så kortet blir stående som det er.
        self.side.route("**/sammendrag/steg/", lambda route: None)
        self.gaa_til(f"/notater/{notat.pk}/")
        self.side.wait_for_selector("#sammendrag-status p")
        self.sjekk("S7 sammendraget lages")

    def test_s7_sammendrag_blir_ferdig_uten_ny_innlasting(self):
        notat = self._sammendrag(status=Sammendragstatus.VENTER)
        self.gaa_til(f"/notater/{notat.pk}/")
        self.side.wait_for_selector("#sammendrag dl dt", timeout=15000)
        self.assertEqual(
            Sammendrag.objects.get(notat=notat).status, Sammendragstatus.FERDIG
        )
        self.sjekk("S7 sammendraget er ferdig etter HTMX")

    def test_s7_sammendrag_ferdig(self):
        self.seed()
        self.gaa_til(f"/notater/{self.notat(HTML).pk}/")
        self.side.wait_for_selector("#sammendrag dl")
        self.sjekk("S7 sammendraget er ferdig")

    def test_s7_sammendrag_feilet(self):
        notat = self._sammendrag(
            status=Sammendragstatus.FEILET, feilkode=Feilkode.TIMEOUT
        )
        self.gaa_til(f"/notater/{notat.pk}/")
        self.side.wait_for_selector("#sammendrag-status [role=alert]")
        self.sjekk("S7 sammendraget feilet")

    def test_s7_sammendrag_ingen_serverkontakt(self):
        notat = self._sammendrag(status=Sammendragstatus.VENTER)
        self.side.route("**/sammendrag/steg/", lambda route: route.fulfill(status=500))
        self.gaa_til(f"/notater/{notat.pk}/")
        self.side.wait_for_selector(
            f"#sammendrag-status [role=alert]:has-text('{feilmeldinger.INGEN_SERVERKONTAKT}')"
        )
        # Hjelpeteksten er byttet med en vei videre.
        self.assertFalse(self.side.is_visible("text=Det kan ta opptil to minutter"))
        self.assertTrue(
            self.side.is_visible(
                "#sammendrag-innhold a:has-text('Last inn siden på nytt')"
            )
        )
        self.sjekk("S7 sammendraget uten serverkontakt")

    def _jobb(self, **felt):
        self.seed()
        return Genereringsjobb.objects.create(
            notat=self.notat(TXT), vanskelighetsgrad="lett", antall=5, **felt
        )

    def test_s8_pagar(self):
        jobb = self._jobb()
        # Steget holdes tilbake, så stegene blir stående som de er.
        self.side.route("**/steg/", lambda route: None)
        self.gaa_til(f"/jobber/{jobb.pk}/")
        self.side.wait_for_selector("#fremdrift li")
        self.sjekk("S8 pågår")

    def test_s8_timeout(self):
        jobb = self._jobb(status=Jobbstatus.FEILET, feilkode=Feilkode.TIMEOUT)
        self.gaa_til(f"/jobber/{jobb.pk}/")
        self.side.wait_for_selector("#fremdrift [role=alert]")
        self.sjekk("S8 timeout")

    def test_s8_feil_format(self):
        jobb = self._jobb(status=Jobbstatus.FEILET, feilkode=Feilkode.FORMAT)
        self.gaa_til(f"/jobber/{jobb.pk}/")
        self.side.wait_for_selector("#fremdrift [role=alert]")
        self.sjekk("S8 feil format")

    def test_s8_ingen_serverkontakt(self):
        jobb = self._jobb()
        self.side.route("**/steg/", lambda route: route.fulfill(status=500))
        self.gaa_til(f"/jobber/{jobb.pk}/")
        self.side.wait_for_selector("#fremdrift [role=alert]")
        self.sjekk("S8 ingen serverkontakt")

    # S8b: quizer fra en ZIP-fil (FR-33)

    def _zip_opplasting(self):
        emne = self.emne_uten_notater()
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as arkiv:
            arkiv.writestr("html.txt", "Et notat om HTML. " * 20)
            arkiv.writestr("css.txt", "Et notat om CSS. " * 20)
            arkiv.writestr("video.mp4", b"\x00\x00\x00\x18ftypmp42")
        opplasting = last_opp_zip(
            emne,
            SimpleUploadedFile("notater.zip", buffer.getvalue()),
            emne.eier,
            "middels",
            10,
        )
        return opplasting, list(opplasting.jobber.order_by("pk"))

    def test_s8b_zip_pagar(self):
        opplasting, jobber = self._zip_opplasting()
        Genereringsjobb.objects.filter(pk=jobber[0].pk).update(status=Jobbstatus.LAGER)
        # Steget holdes tilbake, så siden blir stående som den er.
        self.side.route("**/steg/", lambda route: None)
        self.gaa_til(f"/zip/{opplasting.pk}/")
        self.side.wait_for_selector("#zip-liste li ol")
        self.sjekk("S8b pågår")

    def test_s8b_zip_feil_og_hoppet_over(self):
        opplasting, jobber = self._zip_opplasting()
        Genereringsjobb.objects.filter(pk=jobber[0].pk).update(
            status=Jobbstatus.FEILET, feilkode=Feilkode.TIMEOUT
        )
        Genereringsjobb.objects.filter(pk=jobber[1].pk).update(status=Jobbstatus.FERDIG)
        self.gaa_til(f"/zip/{opplasting.pk}/")
        self.side.wait_for_selector("#hoppet-over")
        self.sjekk("S8b feil og hoppet over")

    def test_s6_zip_gir_quizer_og_s4(self):
        emne = self.emne_uten_notater()
        self.gaa_til(f"/emner/{emne.pk}/last-opp/?videre=1")
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as arkiv:
            arkiv.writestr("html.txt", "Et notat om HTML. " * 20)
            arkiv.writestr("css.txt", "Et notat om CSS. " * 20)
        # Brukertest 6.5 (F1): nivå og antall er skjult til en ZIP-fil er valgt.
        zip_valg = self.side.locator("#zip-valg")
        self.assertFalse(zip_valg.is_visible())
        self.side.set_input_files(
            "#id_fil",
            files=[
                {
                    "name": "notater.zip",
                    "mimeType": "application/octet-stream",
                    "buffer": buffer.getvalue(),
                }
            ],
        )
        self.assertTrue(zip_valg.is_visible())
        self.side.check("input[name=vanskelighetsgrad][value=lett]")
        self.side.fill("#id_antall", "5")
        self.side.locator("#opplasting-knapp").click()
        # Fremdriftssiden lager quizene én om gangen og sender til emnet (S4).
        self.side.wait_for_url(f"**/emner/{emne.pk}/", timeout=30000)
        self.assertEqual(
            sorted(Notat.objects.filter(emne=emne).values_list("navn", flat=True)),
            ["css", "html"],
        )
        for notat in Notat.objects.filter(emne=emne):
            quiz = notat.quizer.get()
            self.assertEqual(
                (quiz.vanskelighetsgrad, quiz.sporsmal.count()), ("lett", 5)
            )
        self.sjekk("S4 etter ZIP")

    # S9, S10 og S11

    def test_s9_sporsmal(self):
        self.seed()
        okt = self.pabegynt_forsok()
        self.gaa_til(f"/okter/{okt.pk}/sporsmal/5/")
        self.sjekk("S9 spørsmål")
        # MAR-08: KI-merket får fokus først, så det leses før spørsmålet.
        self.assertEqual(self.side.evaluate("document.activeElement.id"), "ki-merke")

    def test_s9_sporsmal_pa_engelsk(self):
        """Quiz fra javascript-og-dom.txt, som er på engelsk, så `lang="en"` er med."""
        self.seed()
        quiz = generer_synkront(self.notat(TXT), "lett", 5)
        okt = start_eller_fortsett_okt(quiz)
        self.gaa_til(f"/okter/{okt.pk}/sporsmal/1/")
        self.assertEqual(self.side.locator("legend").get_attribute("lang"), "en")
        self.sjekk("S9 spørsmål på engelsk")

    def test_s9_svar_ikke_lagret(self):
        self.seed()
        okt = self.pabegynt_forsok()
        rad = okt.innhold[4]
        fremmed = (
            Alternativ.objects.filter(sporsmal__quiz=okt.quiz)
            .exclude(pk__in=rad["alternativer"])
            .first()
        )
        self.gaa_til(f"/okter/{okt.pk}/sporsmal/5/")
        # Et alternativ som ikke hører til spørsmålet, gir «Svaret ble ikke lagret».
        radio = self.side.locator("input[name=alternativ]").first
        radio.evaluate("(el, verdi) => { el.value = verdi; }", str(fremmed.pk))
        radio.check()
        self.side.get_by_role("button", name="Neste").click()
        self.side.wait_for_selector("#feil-svar")
        self.sjekk("S9 svaret ble ikke lagret")

    def test_s10_ikke_alle_besvart(self):
        self.seed()
        okt = self.pabegynt_forsok()
        self.gaa_til(f"/okter/{okt.pk}/lever/")
        self.sjekk("S10 ikke alle besvart")

    def test_s10_lever_med_manglende_svar(self):
        self.seed()
        okt = self.pabegynt_forsok()
        self.gaa_til(f"/okter/{okt.pk}/lever/")
        self.side.get_by_role("button", name="Lever").click(force=True)
        self.side.wait_for_selector("[role=alert]")
        self.sjekk("S10 lever med manglende svar")

    def _levert_med_feil(self):
        svar = (
            Svar.objects.filter(
                okt__type=Okttype.FORSOK,
                okt__status=Oktstatus.LEVERT,
                alternativ__er_riktig=False,
            )
            .select_related("okt")
            .first()
        )
        okt = svar.okt
        nr = next(
            nr
            for nr, rad in enumerate(okt.innhold, start=1)
            if rad["sporsmal"] == svar.sporsmal_id
        )
        return okt, nr

    def test_s11_resultat(self):
        self.seed()
        okt, _ = self._levert_med_feil()
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.sjekk("S11 resultat")
        # MAR-06: poengsummen får fokus, så den leses opp når siden åpnes.
        self.assertEqual(
            self.side.evaluate("document.activeElement.getAttribute('role')"), "status"
        )

    def apne_fasitboks(self, tast="Enter"):
        """Åpner «Vis riktige svar» og «Se fasit for feil svar» (FR-35) med tastaturet,
        så innholdet også sjekkes.

        Boksene er lukket fra start. `tast` åpner hver av dem, lukker den og åpner den
        igjen.
        """
        bokser = self.side.locator("details.fasitboks")
        self.assertGreater(bokser.count(), 0)
        for i in range(bokser.count()):
            boks = bokser.nth(i)
            summary = boks.locator("summary")
            innhold = boks.locator("ul")

            def apen(boks=boks):
                return boks.evaluate("b => b.hasAttribute('open')")

            self.assertFalse(apen())
            self.assertFalse(innhold.is_visible())
            summary.focus()
            self.side.keyboard.press(tast)
            innhold.wait_for(state="visible")
            self.assertTrue(apen())
            self.side.keyboard.press(tast)
            innhold.wait_for(state="hidden")
            self.assertFalse(apen())
            self.side.keyboard.press(tast)
            innhold.wait_for(state="visible")
            self.assertTrue(apen())
        # Tastaturet ruller siden ned til boksen. Da kan en «Meld som feil»-lenke
        # havne delvis under det sticky toppfeltet, og axe teller den som for liten
        # (target-size). Hvor mye som skjules, avhenger av skriftene, så det feilet
        # på Linux i CI, men ikke på Windows. Axe sjekker fra toppen av siden, der
        # ingenting ligger under toppfeltet. Innholdet i boksen sjekkes like fullt.
        self.side.evaluate("window.scrollTo(0, 0)")

    def test_s11_resultat_riktige_svar_apne(self):
        self.seed()
        okt, _ = self._levert_med_feil()
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.apne_fasitboks()
        self.sjekk("S11 resultat med riktige svar åpne")

    def test_s11_resultat_riktige_svar_apne_med_mellomrom(self):
        self.seed()
        okt, _ = self._levert_med_feil()
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.apne_fasitboks(tast=" ")
        self.sjekk("S11 resultat med riktige svar åpne (mellomrom)")

    def test_meld_som_feil(self):
        self.seed()
        okt, nr = self._levert_med_feil()
        self.gaa_til(f"/okter/{okt.pk}/meld/{nr}/")
        self.sjekk("Meld som feil")

    # S12

    def test_s12_sporsmal(self):
        self.seed()
        okt = start_eller_fortsett_okt(notat=self.notat(DOCX))
        self.gaa_til(f"/okter/{okt.pk}/sporsmal/1/")
        self.sjekk("S12 spørsmål")

    def test_s12_resultat(self):
        self.seed()
        okt = Okt.objects.get(type=Okttype.OVING, status=Oktstatus.LEVERT)
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.sjekk("S12 resultat")

    def test_s12_resultat_riktige_svar_apne(self):
        self.seed()
        Okt.objects.filter(type=Okttype.OVING, status=Oktstatus.PABEGYNT).delete()
        okt = start_eller_fortsett_okt(notat=self.notat(DOCX))
        for rad in okt.innhold:
            feil = Alternativ.objects.filter(
                sporsmal_id=rad["sporsmal"], er_riktig=False
            ).first()
            lagre_svar(okt, feil.sporsmal, feil)
        lever_okt(okt)
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.apne_fasitboks()
        self.sjekk("S12 resultat med riktige svar åpne")

    # S13–S16

    def test_s13_slett_emne(self):
        self.seed()
        emne = Emne.objects.get(navn="Webutvikling")
        self.gaa_til(f"/emner/{emne.pk}/slett/")
        self.sjekk("S13")

    def test_s13b_slett_notat(self):
        self.seed()
        self.gaa_til(f"/notater/{self.notat(HTML).pk}/slett/")
        self.sjekk("S13b")

    def test_s13c_slett_quiz(self):
        self.seed()
        quiz = self.notat(HTML).quizer.first()
        self.gaa_til(f"/quizer/{quiz.pk}/slett/")
        self.sjekk("S13c")

    def _slett_og_sjekk_melding(self, sti, tilstand, melding):
        """Sletter fra S13, S13b eller S13c. Målsiden har statusmeldingen, og den har fokus."""
        self.gaa_til(sti)
        self.side.locator("main form button[type=submit]").click()
        self.side.wait_for_selector("main [role=status]")
        self.sjekk(tilstand)
        self.assertEqual(
            self.side.evaluate("document.activeElement.getAttribute('role')"),
            "status",
        )
        self.assertIn(melding, self.side.evaluate("document.activeElement.textContent"))

    def test_s4_etter_sletting_av_notat(self):
        self.seed()
        notat = self.notat(HTML)
        self._slett_og_sjekk_melding(
            f"/notater/{notat.pk}/slett/",
            "S4 etter sletting av notat",
            f"Notatet «{notat.navn}» er slettet.",
        )

    def test_s7_etter_sletting_av_quiz(self):
        self.seed()
        quiz = self.notat(HTML).quizer.first()
        navn = (
            f"{quiz.get_vanskelighetsgrad_display()}, {quiz.sporsmal.count()} spørsmål"
        )
        self._slett_og_sjekk_melding(
            f"/quizer/{quiz.pk}/slett/",
            "S7 etter sletting av quiz",
            f"Quizen «{navn}» fra ",
        )

    def test_s3_etter_sletting_av_emne(self):
        self.seed()
        emne = Emne.objects.get(navn="Webutvikling")
        self._slett_og_sjekk_melding(
            f"/emner/{emne.pk}/slett/",
            "S3 etter sletting av emne",
            "Emnet «Webutvikling» er slettet.",
        )

    def test_s14_fant_ikke_siden(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/emner/999999/")
        self.sjekk("S14")

    def test_s15_personvern_utlogget(self):
        self.gaa_til("/personvern/")
        self.sjekk("S15 utlogget")

    def test_s15_personvern_innlogget(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/personvern/")
        self.sjekk("S15 innlogget")

    def test_s16_tom(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/emner/ny/")
        self.sjekk("S16 tom")

    def test_s16_feil(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/emner/ny/")
        self.side.get_by_role("button", name="Opprett emne").click()
        self.side.wait_for_selector("[aria-invalid=true]")
        self.sjekk("S16 tomt navn")

    # S17 Konto og S18 Slett konto (FR-37, FR-38)

    def test_s17_konto(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/konto/")
        self.sjekk("S17 tom")

    def test_s17_feil(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/konto/")
        self.side.fill("#navaerende-passord", "feil-passord")
        self.side.fill("#nytt-passord", "kort")
        self.side.fill("#gjenta-passord", "annet")
        self.side.get_by_role("button", name="Endre passord").click()
        self.side.wait_for_selector("[aria-invalid=true]")
        self.sjekk("S17 feil")
        self.assertEqual(self.side.evaluate("document.activeElement.id"), "feil")

    def test_s17_passordet_er_endret(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/konto/")
        self.side.fill("#navaerende-passord", PASSORD)
        self.side.fill("#nytt-passord", "et-nytt-passord")
        self.side.fill("#gjenta-passord", "et-nytt-passord")
        self.side.get_by_role("button", name="Endre passord").click()
        self.side.wait_for_selector("main [role=status]")
        self.sjekk("S17 passordet er endret")
        self.assertIn(
            feilmeldinger.PASSORD_ENDRET,
            self.side.evaluate("document.activeElement.textContent"),
        )

    def test_s18_slett_konto(self):
        self.seed()
        self.gaa_til("/konto/slett/")
        self.sjekk("S18")

    def test_s18_feil_passord(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/konto/slett/")
        self.side.fill("#passord", "feil-passord")
        self.side.get_by_role("button", name="Slett kontoen og alt innhold").click()
        self.side.wait_for_selector("[aria-invalid=true]")
        self.sjekk("S18 feil passord")
        self.assertEqual(self.side.evaluate("document.activeElement.id"), "feil")

    def test_s1_etter_sletting_av_konto(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/konto/slett/")
        self.side.fill("#passord", PASSORD)
        self.side.get_by_role("button", name="Slett kontoen og alt innhold").click()
        self.side.wait_for_selector("main [role=status]")
        self.assertIn("/logg-inn/", self.side.url)
        self.sjekk("S1 etter sletting av konto")
        self.assertIn(
            feilmeldinger.KONTO_SLETTET,
            self.side.evaluate("document.activeElement.textContent"),
        )

    # Søk i navigasjonspanelet (spec-sok-i-navigasjonspanelet). Standardvinduet er bredere
    # enn lg, så panelet vises.

    def _synlig(self, selector):
        return self.side.locator(selector).is_visible()

    def _apen(self, selector):
        return self.side.locator(selector).evaluate(
            "li => li.querySelector(':scope > details').open"
        )

    def _emne(self, emne):
        return f'[data-navsok="emne"]:has(> a[href="/emner/{emne.pk}/"])'

    def _notat(self, notat):
        return f'[data-navsok="notat"]:has(> a[href="/notater/{notat.pk}/"])'

    def _vent_pa_status(self, tekst):
        """Statuslinja oppdateres litt etter siste tastetrykk (aria-live)."""
        self.side.wait_for_function(
            "tekst => document.getElementById('navsok-status').textContent === tekst",
            arg=tekst,
        )

    def test_sok_i_navigasjonspanelet(self):
        bruker = self.seed()
        notat = self.notat(HTML)
        annet = self.notat(DOCX)
        emnet = self._emne(notat.emne)
        okonomi = self._emne(opprett_emne(bruker, "Økonomi og årsregnskap"))
        ovelser = self._emne(opprett_emne(bruker, "Øvelser i læring"))
        notatet = self._notat(notat)
        andre = self._notat(annet)
        self.gaa_til("/")
        felt = self.side.get_by_label("Søk i emner og notater")
        self.assertTrue(felt.is_visible())
        self.assertEqual(felt.get_attribute("type"), "search")
        status = self.side.locator("#navsok-status")
        self.assertEqual(status.get_attribute("aria-live"), "polite")
        innhold = self.side.locator("main").bounding_box()

        # Notatnavnet med store bokstaver: bare emnet og notatet vises, og de er åpne.
        felt.fill(notat.navn.upper())
        self.assertTrue(self._synlig(emnet))
        self.assertFalse(self._synlig(okonomi))
        self.assertTrue(self._synlig(notatet))
        self.assertFalse(self._synlig(andre))
        self.assertTrue(self._apen(emnet))
        self.assertTrue(self._apen(notatet))
        self._vent_pa_status("1 treff")
        self.assertEqual(self.side.locator("main").bounding_box(), innhold)
        self.sjekk("Navigasjonspanelet med søk")

        # Esc tømmer feltet, og alt er som før: synlig og lukket (S3).
        felt.press("Escape")
        self.assertEqual(felt.input_value(), "")
        self.assertEqual(self.side.locator("[data-navsok][hidden]").count(), 0)
        self.assertEqual(self.side.locator(".navpanel details[open]").count(), 0)
        self._vent_pa_status("")

        # «N treff» er antall emne- og notatrader som selv passer. «-og-» står i to av de
        # tre notatnavnene i Webutvikling, men i ingen emnenavn.
        felt.fill("-og-")
        self._vent_pa_status("2 treff")
        self.assertTrue(self._synlig(notatet))
        self.assertFalse(self._synlig(andre))
        self.assertFalse(self._synlig(okonomi))

        # Æ, ø og å, med og uten norske bokstaver.
        for sok, emne, ikke in (
            ("okonomi og arsregnskap", okonomi, ovelser),
            ("Oekonomi", okonomi, ovelser),
            ("Aarsregnskap", okonomi, ovelser),
            ("ovelse", ovelser, okonomi),
            ("laering", ovelser, okonomi),
        ):
            with self.subTest(sok=sok):
                felt.fill(sok)
                self.assertTrue(self._synlig(emne))
                self.assertTrue(self._apen(emne))
                self.assertFalse(self._synlig(ikke))
                self.assertFalse(self._synlig(emnet))

        # Quiztekstene søkes ikke i.
        felt.fill("lett")
        self._vent_pa_status("Ingen treff")
        self.assertFalse(self._synlig(emnet))

        # Ingen treff.
        felt.fill("finnes ikke")
        self.assertFalse(self._synlig(emnet))
        self.assertFalse(self._synlig(okonomi))
        self._vent_pa_status("Ingen treff")
        self.sjekk("Navigasjonspanelet uten treff")

    def test_sok_pa_s7_gir_tilbake_det_som_var_apent(self):
        bruker = self.seed()
        notat = self.notat(HTML)
        emnet = self._emne(notat.emne)
        notatet = self._notat(notat)
        opprett_emne(bruker, "Økonomi og årsregnskap")
        self.gaa_til(f"/notater/{notat.pk}/")
        lenker = self.side.locator(".navpanel [aria-current]")
        for_sok = lenker.evaluate_all(
            "ls => ls.map(l => [l.getAttribute('href'), l.getAttribute('aria-current')])"
        )
        self.assertTrue(self._apen(emnet))
        self.assertTrue(self._apen(notatet))

        felt = self.side.get_by_label("Søk i emner og notater")
        felt.fill("okonomi")
        self.assertFalse(self._synlig(emnet))
        self.assertFalse(self._apen(emnet))

        felt.press("Escape")
        self.assertTrue(self._synlig(emnet))
        self.assertTrue(self._apen(emnet))
        self.assertTrue(self._apen(notatet))
        self.assertEqual(
            lenker.evaluate_all(
                "ls => ls.map(l => [l.getAttribute('href'), l.getAttribute('aria-current')])"
            ),
            for_sok,
        )
        self.sjekk("S7 etter søk i panelet")

    def test_sokefeltet_vises_ikke_uten_javascript(self):
        self.kontekst.close()
        self.kontekst = self.nettleser.new_context(
            locale="nb-NO", java_script_enabled=False
        )
        self.side = self.kontekst.new_page()
        self.seed()
        self.gaa_til("/")
        self.assertTrue(self._synlig('nav[aria-label="Emner og notater"]'))
        self.assertFalse(self._synlig("#navsok"))

    # Menyen åpen, så lenkene i den også sjekkes.

    def test_meny_apen(self):
        self.logg_inn(self.bruker())
        self.gaa_til("/")
        self.side.locator("details.meny summary").click()
        self.side.wait_for_selector("nav[aria-label=Hovedmeny]", state="visible")
        self.sjekk("Menyen åpen")

    # Mobil: 320 px bredde, så target-size og mobiloppsettet også sjekkes.

    def mobil(self):
        self.side.set_viewport_size({"width": 320, "height": 640})

    def test_mobil_s1(self):
        self.mobil()
        self.gaa_til("/logg-inn/")
        self.sjekk("S1 på 320 px")

    def test_mobil_s3_testbrukeren_meny_apen(self):
        self.seed()
        self.mobil()
        self.gaa_til("/")
        self.side.locator("details.meny summary").click()
        self.side.wait_for_selector("nav[aria-label=Hovedmeny]", state="visible")
        self.sjekk("S3 testbrukeren med menyen åpen på 320 px")
        # MAR-09: menyen står innenfor skjermen, og siden ruller ikke sidelengs.
        boks = self.side.locator("nav[aria-label=Hovedmeny]").bounding_box()
        self.assertGreaterEqual(boks["x"], 0)
        self.assertLessEqual(boks["x"] + boks["width"], 320)
        self.assertFalse(
            self.side.evaluate(
                "document.documentElement.scrollWidth > document.documentElement.clientWidth"
            )
        )

    def test_mobil_s7_med_quizer(self):
        self.seed()
        self.mobil()
        self.gaa_til(f"/notater/{self.notat(HTML).pk}/")
        self.sjekk("S7 med quizer på 320 px")

    def test_mobil_s9_sporsmal(self):
        self.seed()
        okt = self.pabegynt_forsok()
        self.mobil()
        self.gaa_til(f"/okter/{okt.pk}/sporsmal/5/")
        self.sjekk("S9 spørsmål på 320 px")

    def test_mobil_s11_resultat(self):
        self.seed()
        okt, _ = self._levert_med_feil()
        self.mobil()
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.sjekk("S11 resultat på 320 px")

    def test_mobil_s11_resultat_riktige_svar_apne(self):
        self.seed()
        okt, _ = self._levert_med_feil()
        self.mobil()
        self.gaa_til(f"/okter/{okt.pk}/resultat/")
        self.apne_fasitboks()
        self.sjekk("S11 resultat med riktige svar åpne på 320 px")
        self.assertFalse(
            self.side.evaluate(
                "document.documentElement.scrollWidth > document.documentElement.clientWidth"
            )
        )

    # Testen selv: et brudd gir feil med regel, selector og URL.

    def test_brudd_gir_feil_med_regel_selector_og_url(self):
        self.gaa_til("/logg-inn/")
        self.side.evaluate(
            """() => {
                const bilde = document.createElement("img");
                bilde.id = "uten-alt";
                bilde.src = "/static/img/favicon.svg";
                document.querySelector("main").append(bilde);
            }"""
        )
        with self.assertRaises(AssertionError) as feil:
            self.sjekk("Med brudd")
        melding = str(feil.exception)
        self.assertIn("image-alt", melding)
        self.assertIn("#uten-alt", melding)
        self.assertIn(f"{self.live_server_url}/logg-inn/", melding)
