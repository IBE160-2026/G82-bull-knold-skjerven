"""Tester for sammendrag og begrepsliste (FR-36).

Én test per rad i I/O-matrisen i spec-sammendrag-og-begrepsliste.md, og tester for
HTMX-flyten på S7, ZIP-flyten på S8b, tilgang og cascade ved sletting.
"""

import itertools
import re
from datetime import timedelta
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

import ki
from farequiz import feilmeldinger
from ki import Begrep, SammendragUtkast
from studier.models import (
    Emne,
    Feilkode,
    Genereringsjobb,
    Jobbstatus,
    Notat,
    Sammendrag,
    Sammendragstatus,
    Zipopplasting,
)
from studier.services.emner import slett_emne
from studier.services.sammendrag import kjor_sammendrag, lag_synkront
from studier.services.sletting import slett_notat
from studier.tests.fabrikk import lag_bruker, lag_kjede
from studier.tests.test_slett_emne import MedFilerTestCase, _innlogget
from studier.tests.test_zip import TRE_GYLDIGE, _opplastet

NOTAT = (
    "HTML gir struktur til nettsider. Semantiske elementer gjør siden lettere å "
    "forstå for skjermlesere. Elementet Main markerer hovedinnholdet på siden. "
    "Overskrifter bør komme i riktig rekkefølge på siden. "
).encode()
SPOR = re.compile(r'hx-vals=\'\{"vist": "([^"]*)"\}\'')


def modellutkast(sprak="nb"):
    return SammendragUtkast(
        sprak=sprak,
        avsnitt=("Første avsnitt.", "Andre avsnitt."),
        begreper=(Begrep("DOM", "Treet av elementer."),),
        modell="claude-sonnet-5-5",
        prompt_versjon="1",
        testmodus=False,
    )


class SammendragTestCase(MedFilerTestCase):
    def setUp(self):
        super().setUp()
        self.emne = Emne.objects.create(eier=self.bruker, navn="Webutvikling")

    def last_opp(self, navn="html.txt", innhold=NOTAT):
        svar = self.client.post(
            f"/emner/{self.emne.pk}/last-opp/",
            {"fil": SimpleUploadedFile(navn, innhold)},
        )
        notat = Notat.objects.latest("pk")
        self.assertRedirects(svar, f"/notater/{notat.pk}/")
        return notat

    def steg(self, notat, vist="lager"):
        return self.client.post(f"/notater/{notat.pk}/sammendrag/steg/", {"vist": vist})

    def kjor_alle(self, notat, maks=10):
        """Driver kortet slik HTMX gjør, til det ikke spør mer. Gir siste svar."""
        vist = "lager"
        for _ in range(maks):
            svar = self.steg(notat, vist)
            treff = SPOR.search(svar.content.decode())
            if treff is None:
                return svar
            vist = treff.group(1)
        self.fail("Sammendraget ble ikke ferdig.")

    def s7(self, notat):
        return self.client.get(f"/notater/{notat.pk}/").content.decode()


class VanligOpplastingTest(SammendragTestCase):
    def test_opplasting_gir_s7_som_lager_og_viser_sammendraget(self):
        notat = self.last_opp()
        sammendrag = notat.sammendrag
        self.assertEqual(sammendrag.status, Sammendragstatus.VENTER)

        html = self.s7(notat)
        self.assertIn('<h2 id="sammendrag-overskrift"', html)
        self.assertIn("Lager sammendrag …", html)
        self.assertIn(f'hx-post="/notater/{notat.pk}/sammendrag/steg/"', html)
        self.assertIn("js/htmx.min.js", html)
        self.assertIn("js/fremdrift.js", html)
        # Bare statuslinjen ligger i aria-live-regionen.
        self.assertRegex(
            html,
            r'<div id="sammendrag-status" aria-live="polite"[^>]*>\s*'
            r"<p[^>]*>Lager sammendrag …</p>\s*</div>",
        )
        # Kortet står over quizene og skjemaet for ny quiz er der fortsatt.
        self.assertIn('id="ny-quiz-overskrift"', html)

        svar = self.kjor_alle(notat)
        fragment = svar.content.decode()
        self.assertIn('id="sammendrag-status" hx-swap-oob="innerHTML"', fragment)
        self.assertIn('<p class="sr-only">Sammendraget er klart.</p>', fragment)
        self.assertNotIn("hx-post", fragment)

        sammendrag.refresh_from_db()
        self.assertEqual(sammendrag.status, Sammendragstatus.FERDIG)
        self.assertIs(sammendrag.testmodus, True)
        html = self.s7(notat)
        self.assertNotIn("Lager sammendrag", html)
        self.assertNotIn("js/htmx.min.js", html)
        self.assertIn(">Testmodus</span>", html)
        self.assertIn(feilmeldinger.TESTMODUS_SAMMENDRAG, html)
        self.assertIn('<p class="mb-3">HTML gir struktur til nettsider.', html)
        self.assertIn("<dl", html)
        self.assertIn('<dt class="font-semibold">', html)
        self.assertNotIn('lang="en"', html)
        # Statuslinjen er tom når sammendraget alt var ferdig.
        self.assertNotIn("Sammendraget er klart.", html)

    def test_uendret_tilstand_bytter_bare_sporreelementet(self):
        notat = self.last_opp()
        Sammendrag.objects.filter(notat=notat).update(i_gang=True)
        fragment = self.steg(notat, "lager").content.decode()
        self.assertNotIn("hx-swap-oob", fragment)
        # Ikke kjørt: spør igjen etter 1 s.
        self.assertIn('hx-trigger="load delay:1s"', fragment)
        self.assertEqual(notat.sammendrag.status, Sammendragstatus.VENTER)

    def test_kortet_med_sammendrag_fra_modellen_er_merket_laget_av_ki(self):
        notat = self.last_opp()
        with mock.patch.object(ki, "oppsummer", return_value=modellutkast()):
            lag_synkront(notat)
        html = self.s7(notat)
        self.assertIn(">Laget av KI</span>", html)
        self.assertIn("Claude Sonnet 5.5 · Kan inneholde feil.", html)
        self.assertNotIn(feilmeldinger.TESTMODUS_SAMMENDRAG, html)
        self.assertIn('<dt class="font-semibold">DOM</dt>', html)

    def test_engelsk_notat_far_lang_en(self):
        notat = self.last_opp()
        with mock.patch.object(ki, "oppsummer", return_value=modellutkast("en-GB")):
            lag_synkront(notat)
        html = self.s7(notat)
        self.assertIn('<div lang="en-GB">', html)
        self.assertIn('<dl lang="en-GB"', html)

    def test_ingen_ki_kall_i_transaksjonen_ved_opplasting(self):
        with mock.patch.object(ki, "oppsummer") as oppsummer:
            notat = self.last_opp()
        oppsummer.assert_not_called()
        self.assertEqual(notat.sammendrag.status, Sammendragstatus.VENTER)

    def test_avvist_fil_lager_ikke_sammendrag(self):
        self.client.post(
            f"/emner/{self.emne.pk}/last-opp/",
            {"fil": SimpleUploadedFile("video.mp4", b"x")},
        )
        self.assertFalse(Sammendrag.objects.exists())


class ForlattOgApnetIgjenTest(SammendragTestCase):
    def test_rad_i_lager_uten_i_gang_gar_videre_nar_s7_apnes(self):
        notat = self.last_opp()
        Sammendrag.objects.filter(notat=notat).update(
            status=Sammendragstatus.LAGER, startet=timezone.now()
        )
        html = self.s7(notat)
        self.assertIn("Lager sammendrag …", html)
        self.assertIn('id="sammendrag-spor"', html)
        self.kjor_alle(notat)
        self.assertEqual(
            Sammendrag.objects.get(notat=notat).status, Sammendragstatus.FERDIG
        )


class FeilerTest(SammendragTestCase):
    def test_feil_viser_teksten_og_prov_igjen_og_quizskjemaet_virker(self):
        notat = self.last_opp()
        for kode in (Feilkode.TIMEOUT, Feilkode.API_FEIL):
            with self.subTest(kode=kode):
                Sammendrag.objects.filter(notat=notat).update(
                    status=Sammendragstatus.VENTER, feilkode=""
                )
                with (
                    mock.patch.object(ki, "oppsummer", side_effect=ki.KIFeil(kode)),
                    self.assertLogs("studier.services.sammendrag", "WARNING"),
                ):
                    fragment = self.kjor_alle(notat).content.decode()
                tekst = feilmeldinger.sammendrag_feilet(kode)
                self.assertIn(
                    f'<p role="alert" class="mb-2 font-semibold text-error">{tekst}</p>',
                    fragment,
                )
                self.assertIn("Prøv igjen", fragment)
                self.assertNotIn("autofocus", fragment)
                html = self.s7(notat)
                self.assertIn(tekst, html)
                self.assertIn(f'action="/notater/{notat.pk}/sammendrag/"', html)

        # Quizen lages som før.
        svar = self.client.post(
            f"/notater/{notat.pk}/", {"vanskelighetsgrad": "lett", "antall": "5"}
        )
        jobb = Genereringsjobb.objects.get(notat=notat)
        self.assertRedirects(svar, f"/jobber/{jobb.pk}/", fetch_redirect_response=False)

        # «Prøv igjen» setter raden tilbake til `venter` og går til kortet på S7.
        svar = self.client.post(f"/notater/{notat.pk}/sammendrag/")
        self.assertRedirects(svar, f"/notater/{notat.pk}/#sammendrag")
        rad = Sammendrag.objects.get(notat=notat)
        self.assertEqual((rad.status, rad.feilkode, rad.runde), ("venter", "", 1))
        self.kjor_alle(notat)
        self.assertEqual(
            Sammendrag.objects.get(notat=notat).status, Sammendragstatus.FERDIG
        )

    def test_prov_igjen_endrer_ikke_et_ferdig_sammendrag(self):
        notat = self.last_opp()
        lag_synkront(notat)
        for_ = Sammendrag.objects.filter(notat=notat).values().get()
        self.client.post(f"/notater/{notat.pk}/sammendrag/")
        self.assertEqual(Sammendrag.objects.filter(notat=notat).values().get(), for_)

    def test_feilteksten_for_format_nevner_ikke_quiz(self):
        self.assertNotIn("quiz", feilmeldinger.sammendrag_feilet("format"))
        self.assertNotIn("quiz", feilmeldinger.sammendrag_feilet("for_lite_innhold"))
        self.assertEqual(
            feilmeldinger.sammendrag_feilet("timeout"),
            feilmeldinger.generering_feilet("timeout"),
        )
        self.assertEqual(
            feilmeldinger.sammendrag_feilet("ukjent"),
            feilmeldinger.generering_feilet("api_feil"),
        )

    def test_uventet_feil_gir_api_feil(self):
        notat = self.last_opp()
        with (
            mock.patch.object(ki, "oppsummer", side_effect=RuntimeError("x")),
            self.assertLogs("studier.services.sammendrag", "ERROR"),
        ):
            self.kjor_alle(notat)
        rad = Sammendrag.objects.get(notat=notat)
        self.assertEqual((rad.status, rad.feilkode), ("feilet", "api_feil"))
        self.assertIs(rad.i_gang, False)


class FormatfeilTest(SammendragTestCase):
    def test_formatfeil_i_runde_1_gir_ny_runde(self):
        notat = self.last_opp()
        with mock.patch.object(
            ki,
            "oppsummer",
            side_effect=[ki.KIFeil(Feilkode.FORMAT), modellutkast()],
        ) as oppsummer:
            self.kjor_alle(notat)
        self.assertEqual(oppsummer.call_count, 2)
        rad = Sammendrag.objects.get(notat=notat)
        self.assertEqual((rad.status, rad.runde), ("ferdig", 2))

    def test_formatfeil_to_ganger_gir_feilet_format(self):
        notat = self.last_opp()
        with (
            mock.patch.object(
                ki, "oppsummer", side_effect=ki.KIFeil(Feilkode.FORMAT)
            ) as oppsummer,
            self.assertLogs("studier.services.sammendrag", "WARNING"),
        ):
            self.kjor_alle(notat)
        self.assertEqual(oppsummer.call_count, 2)
        rad = Sammendrag.objects.get(notat=notat)
        self.assertEqual((rad.status, rad.feilkode), ("feilet", "format"))


class HengerTest(SammendragTestCase):
    def test_lager_over_fristen_gir_timeout_nar_s7_apnes(self):
        notat = self.last_opp()
        Sammendrag.objects.filter(notat=notat).update(
            status=Sammendragstatus.LAGER,
            i_gang=True,
            startet=timezone.now() - timedelta(seconds=200),
        )
        with self.assertLogs("studier.services.sammendrag", "WARNING"):
            html = self.s7(notat)
        self.assertIn(feilmeldinger.sammendrag_feilet("timeout"), html)
        rad = Sammendrag.objects.get(notat=notat)
        self.assertEqual((rad.status, rad.feilkode), ("feilet", "timeout"))
        self.assertIs(rad.i_gang, False)

    def test_steget_ser_ogsa_fristen(self):
        notat = self.last_opp()
        Sammendrag.objects.filter(notat=notat).update(
            status=Sammendragstatus.LAGER,
            startet=timezone.now() - timedelta(seconds=200),
        )
        with (
            mock.patch.object(ki, "oppsummer") as oppsummer,
            self.assertLogs("studier.services.sammendrag", "WARNING"),
        ):
            self.kjor_alle(notat)
        oppsummer.assert_not_called()
        self.assertEqual(Sammendrag.objects.get(notat=notat).feilkode, "timeout")

    def test_raden_tas_og_settes_til_lager_i_samme_oppdatering(self):
        """Krasjer prosessen under KI-kallet, står raden i `lager` med `startet`,
        aldri i `venter` med `i_gang`, så `utlop` kan rydde den (AD-9)."""
        notat = self.last_opp()
        rad = notat.sammendrag
        under_kallet = {}

        def oppsummer(*args, **kwargs):
            under_kallet.update(
                Sammendrag.objects.filter(pk=rad.pk)
                .values("status", "i_gang", "startet")
                .get()
            )
            return modellutkast()

        with mock.patch.object(ki, "oppsummer", side_effect=oppsummer):
            kjor_sammendrag(rad.pk)
        self.assertEqual(under_kallet["status"], Sammendragstatus.LAGER)
        self.assertIs(under_kallet["i_gang"], True)
        self.assertIsNotNone(under_kallet["startet"])
        # Står raden igjen slik etter fristen, gir neste lesing `timeout`.
        Sammendrag.objects.filter(pk=rad.pk).update(
            status=Sammendragstatus.LAGER,
            i_gang=True,
            startet=timezone.now() - timedelta(seconds=200),
        )
        with self.assertLogs("studier.services.sammendrag", "WARNING"):
            self.assertIs(kjor_sammendrag(rad.pk), False)
        rad.refresh_from_db()
        self.assertEqual((rad.status, rad.feilkode), ("feilet", "timeout"))

    def test_i_gang_et_annet_sted_kjores_ikke_pa_nytt(self):
        notat = self.last_opp()
        rad = notat.sammendrag
        Sammendrag.objects.filter(pk=rad.pk).update(i_gang=True)
        with mock.patch.object(ki, "oppsummer") as oppsummer:
            self.assertIs(kjor_sammendrag(rad.pk), False)
        oppsummer.assert_not_called()


class EldreNotatTest(SammendragTestCase):
    def test_notat_uten_rad_viser_lag_sammendrag(self):
        notat = Notat.objects.create(
            emne=self.emne,
            fil=f"notater/{self.bruker.pk}/gammel.txt",
            originalnavn="gammel.txt",
            navn="gammel",
            filtype="txt",
            storrelse=10,
        )
        html = self.s7(notat)
        self.assertIn("Notatet har ikke sammendrag ennå.", html)
        self.assertIn(">Lag sammendrag</button>", html)
        self.assertNotIn('id="sammendrag-spor"', html)
        svar = self.client.post(f"/notater/{notat.pk}/sammendrag/")
        self.assertRedirects(svar, f"/notater/{notat.pk}/#sammendrag")
        self.assertEqual(notat.sammendrag.status, Sammendragstatus.VENTER)

    def test_steg_uten_rad_gir_kortet_uten_ny_sporring(self):
        notat = Notat.objects.create(
            emne=self.emne,
            fil="notater/x.txt",
            originalnavn="x.txt",
            navn="x",
            filtype="txt",
            storrelse=1,
        )
        fragment = self.steg(notat).content.decode()
        self.assertIn(">Lag sammendrag</button>", fragment)
        self.assertNotIn("hx-post", fragment)


class TilgangTest(SammendragTestCase):
    def test_annens_notat_gir_404_og_endrer_ingenting(self):
        kari = _innlogget(lag_bruker("kari@eks.no"))
        karis = lag_kjede(kari)[Notat]
        Sammendrag.objects.filter(notat=karis).update(
            status=Sammendragstatus.FEILET, feilkode="timeout"
        )
        for_ = list(Sammendrag.objects.values())
        lag = f"/notater/{karis.pk}/sammendrag/"
        steg = f"/notater/{karis.pk}/sammendrag/steg/"
        self.assertEqual(self.client.post(lag).status_code, 404)
        # Steg-svaret er det samme som for et notat som ikke finnes (8.12).
        svar = self.client.post(steg)
        self.assertContains(svar, feilmeldinger.SAMMENDRAG_FINNES_IKKE)
        ukjent = self.client.post("/notater/999999/sammendrag/steg/")
        self.assertEqual(svar.content, ukjent.content)
        for url in (lag, steg):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(list(Sammendrag.objects.values()), for_)

    def test_annens_zip_i_prov_igjen_gir_404(self):
        notat = self.last_opp()
        kari = _innlogget(lag_bruker("kari@eks.no"))
        karis_zip = lag_kjede(kari, zip=True)[Zipopplasting]
        svar = self.client.post(
            f"/notater/{notat.pk}/sammendrag/", {"zip": karis_zip.pk}
        )
        self.assertEqual(svar.status_code, 404)

    def test_zip_som_ikke_har_notatet_sender_til_s7(self):
        notat = self.last_opp()
        annen = Zipopplasting.objects.create(
            emne=self.emne, vanskelighetsgrad="lett", antall=5
        )
        svar = self.client.post(f"/notater/{notat.pk}/sammendrag/", {"zip": annen.pk})
        self.assertRedirects(svar, f"/notater/{notat.pk}/#sammendrag")


class SlettetNotatTest(SammendragTestCase):
    def test_steg_etter_sletting_gir_sluttfragment(self):
        notat = self.last_opp()
        with self.captureOnCommitCallbacks(execute=True):
            slett_notat(notat)
        svar = self.steg(notat)
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn(feilmeldinger.SAMMENDRAG_FINNES_IKKE, html)
        self.assertNotIn("hx-post", html)

    def test_sletting_av_notat_og_emne_sletter_sammendraget(self):
        notat = self.last_opp()
        andre = self.last_opp("css.txt")
        with self.captureOnCommitCallbacks(execute=True):
            slett_notat(notat)
        self.assertFalse(Sammendrag.objects.filter(notat_id=notat.pk).exists())
        self.assertTrue(Sammendrag.objects.filter(notat=andre).exists())
        with self.captureOnCommitCallbacks(execute=True):
            slett_emne(self.emne)
        self.assertFalse(Sammendrag.objects.exists())


class ZipTest(SammendragTestCase):
    def send_zip(self, filer=TRE_GYLDIGE):
        svar = self.client.post(
            f"/emner/{self.emne.pk}/last-opp/",
            {"fil": _opplastet(filer), "vanskelighetsgrad": "lett", "antall": "5"},
        )
        opplasting = Zipopplasting.objects.get()
        self.assertRedirects(svar, f"/zip/{opplasting.pk}/")
        return opplasting

    def zip_steg(self, opplasting, vist):
        return self.client.post(f"/zip/{opplasting.pk}/steg/", {"vist": vist})

    def kjor_zip(self, opplasting, maks=40, etter_steg=None):
        vist = ""
        for _ in range(maks):
            svar = self.zip_steg(opplasting, vist)
            if etter_steg:
                etter_steg()
            treff = SPOR.search(svar.content.decode())
            if treff is None:
                return svar
            vist = treff.group(1)
        self.fail("S8b ble ikke ferdig.")

    def test_s8b_lager_alle_quizene_og_sa_sammendragene_en_om_gangen(self):
        opplasting = self.send_zip()
        self.assertEqual(
            list(Sammendrag.objects.values_list("status", flat=True)),
            ["venter"] * 3,
        )
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn("0 av 3 quizer og 0 av 3 sammendrag er klare.", html)
        self.assertIn("Sammendrag: venter", html)

        notater = list(Notat.objects.order_by("pk"))

        def sjekk_rekkefolge():
            jobber = {j.notat_id: j.status for j in Genereringsjobb.objects.all()}
            sammendrag = {s.notat_id: s.status for s in Sammendrag.objects.all()}
            i_gang = [
                s
                for s in list(jobber.values()) + list(sammendrag.values())
                if s not in ("venter", "ferdig", "feilet")
            ]
            self.assertLessEqual(len(i_gang), 1)
            # Ingen sammendrag starter før alle quizene er ferdige (FR-36).
            if any(s != "venter" for s in sammendrag.values()):
                self.assertTrue(all(s == "ferdig" for s in jobber.values()), jobber)
            # Sammendragene lages i rekkefølgen fra ZIP-en.
            for forrige, neste in itertools.pairwise(notater):
                if sammendrag[neste.pk] != "venter":
                    self.assertEqual(sammendrag[forrige.pk], "ferdig")

        svar = self.kjor_zip(opplasting, etter_steg=sjekk_rekkefolge)
        self.assertEqual(svar["HX-Redirect"], f"/emner/{self.emne.pk}/")
        self.assertEqual(
            list(Sammendrag.objects.values_list("status", flat=True)),
            ["ferdig"] * 3,
        )

    def test_statuslinjen_sier_nar_et_sammendrag_er_klart(self):
        opplasting = self.send_zip()
        meldinger = []
        vist = ""
        for _ in range(40):
            html = self.zip_steg(opplasting, vist).content.decode()
            meldinger += re.findall(r"(\w+): (Sammendraget er klart)\.", html)
            treff = SPOR.search(html)
            if treff is None:
                break
            vist = treff.group(1)
        self.assertEqual([navn for navn, _ in meldinger], ["html", "css", "js"])

    def test_sammendrag_som_feiler_stopper_ikke_quizene(self):
        opplasting = self.send_zip()
        with (
            mock.patch.object(
                ki, "oppsummer", side_effect=ki.KIFeil(Feilkode.API_FEIL)
            ),
            self.assertLogs("studier.services.sammendrag", "WARNING"),
        ):
            svar = self.kjor_zip(opplasting)
        self.assertNotIn("HX-Redirect", svar.headers)
        self.assertEqual(
            list(Genereringsjobb.objects.values_list("status", flat=True)),
            [Jobbstatus.FERDIG] * 3,
        )
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn("3 av 3 quizer og 0 av 3 sammendrag er klare.", html)
        # Bare feilteksten, uten «Prøv igjen.», fordi knappen står rett under.
        self.assertIn("Sammendrag: KI-tjenesten svarte ikke.</p>", html)
        self.assertNotIn("KI-tjenesten svarte ikke. Prøv igjen.", html)
        self.assertIn('<input type="hidden" name="zip"', html)
        notat = Notat.objects.order_by("pk").first()
        svar = self.client.post(
            f"/notater/{notat.pk}/sammendrag/", {"zip": opplasting.pk}
        )
        self.assertRedirects(svar, f"/zip/{opplasting.pk}/")
        self.assertEqual(notat.sammendrag.status, Sammendragstatus.VENTER)
        # S8b driver sammendraget igjen.
        self.kjor_zip(opplasting)
        notat.sammendrag.refresh_from_db()
        self.assertEqual(notat.sammendrag.status, Sammendragstatus.FERDIG)

    def test_ny_sammendragsfeil_varsles_uten_a_varsle_quizfeilen_pa_nytt(self):
        opplasting = self.send_zip({"a.txt": NOTAT})
        jobb = Genereringsjobb.objects.get()
        Genereringsjobb.objects.filter(pk=jobb.pk).update(
            status=Jobbstatus.FEILET, feilkode=Feilkode.TIMEOUT
        )
        vist = f"{jobb.pk}:feilet:venter"
        with (
            mock.patch.object(
                ki, "oppsummer", side_effect=ki.KIFeil(Feilkode.API_FEIL)
            ),
            self.assertLogs("studier.services.sammendrag", "WARNING"),
        ):
            html = self.zip_steg(opplasting, vist).content.decode()
        self.assertIn(
            '<p role="alert" class="mb-2 mt-2 font-semibold text-error">Sammendrag:',
            html,
        )
        self.assertNotIn('<p role="alert" class="mb-2 font-semibold text-error">', html)
        self.assertNotIn("autofocus", html)
        self.assertIn("a: Sammendraget ble ikke laget.", html)

    def test_sammendrag_som_drives_av_s7_vises_som_lages_na(self):
        """venter → lager endrer signaturen, så kortet byttes, også når quizen er uendret."""
        opplasting = self.send_zip({"a.txt": NOTAT})
        jobb = Genereringsjobb.objects.get()
        Genereringsjobb.objects.filter(pk=jobb.pk).update(status=Jobbstatus.FERDIG)
        # S7 har tatt sammendraget og holder på med KI-kallet.
        Sammendrag.objects.update(
            status=Sammendragstatus.LAGER, startet=timezone.now(), i_gang=True
        )
        vist = f"{jobb.pk}:ferdig:venter"
        html = self.zip_steg(opplasting, vist).content.decode()
        self.assertIn('hx-swap-oob="outerHTML"', html)
        self.assertIn("Sammendrag: lages nå", html)
        self.assertIn("a: Lager sammendrag.", html)
        self.assertIn(f"{jobb.pk}:ferdig:lager", html)
        # Uendret signatur bytter ikke kortet igjen.
        html = self.zip_steg(opplasting, f"{jobb.pk}:ferdig:lager").content.decode()
        self.assertNotIn("zip-rad-", html)

    def test_sammendrag_som_henger_far_timeout_pa_s8b(self):
        opplasting = self.send_zip()
        Genereringsjobb.objects.update(status=Jobbstatus.FERDIG)
        forste = Sammendrag.objects.order_by("pk").first()
        # Også når andre sammendrag venter foran i køen, og raden er tatt.
        Sammendrag.objects.filter(pk=forste.pk).update(
            status=Sammendragstatus.LAGER,
            i_gang=True,
            startet=timezone.now() - timedelta(minutes=5),
        )
        with self.assertLogs("studier.services.sammendrag", "WARNING"):
            html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        forste.refresh_from_db()
        self.assertEqual(
            (forste.status, forste.feilkode, forste.i_gang),
            (Sammendragstatus.FEILET, Feilkode.TIMEOUT, False),
        )
        self.assertIn("Sammendrag: " + feilmeldinger.sammendrag_feilet("timeout"), html)

    def test_notat_uten_sammendrag_vises_og_telles_ikke(self):
        opplasting = self.send_zip()
        notat = Notat.objects.order_by("pk").first()
        # Et notat fra før FR-36, uten rad.
        Sammendrag.objects.filter(notat=notat).delete()
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn("Sammendrag: lag det på notatsiden", html)
        self.assertIn("0 av 3 quizer og 0 av 2 sammendrag er klare.", html)
        svar = self.kjor_zip(opplasting)
        self.assertEqual(svar["HX-Redirect"], f"/emner/{self.emne.pk}/")
        self.assertFalse(Sammendrag.objects.filter(notat=notat).exists())

    def test_bare_notater_uten_sammendrag_gir_bare_quizer_i_statuslinjen(self):
        opplasting = self.send_zip({"a.txt": NOTAT})
        Sammendrag.objects.all().delete()
        html = self.client.get(f"/zip/{opplasting.pk}/").content.decode()
        self.assertIn("0 av 1 quizer er klare.</p>", html)
