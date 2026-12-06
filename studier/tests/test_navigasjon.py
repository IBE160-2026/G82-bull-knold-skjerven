"""Tester for navigasjonspanelet (spec-navigasjonspanel), én per rad i I/O-matrisen som kan testes på serversiden."""

import re

from django.contrib.auth.models import AnonymousUser
from django.db import connection
from django.templatetags.static import static
from django.test import RequestFactory, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import resolve
from django.utils import timezone

from farequiz.context_processors import navigasjon
from studier.models import (
    Emne,
    Genereringsjobb,
    Notat,
    Okt,
    Oktstatus,
    Okttype,
    Quiz,
    Sporsmal,
)
from studier.tests.fabrikk import godta, lag_bruker, lag_kjede, lag_olas

PANEL = re.compile(r'<nav aria-label="Emner og notater".*?</nav>', re.DOTALL)


def _apen(url, aria_current="page"):
    """Lenken er markert, og `details` rett etter den er åpen.

    `page` når lenken går til siden man står på (S4 eller S7), ellers `location`.
    """
    return (
        rf'<a href="{re.escape(url)}" class="navpanel-lenke navpanel-aktiv" '
        rf'aria-current="{aria_current}">[^<]*</a>\s*<details open>'
    )


def _lukket(url):
    return rf'<a href="{re.escape(url)}" class="navpanel-lenke">[^<]*</a>\s*<details>'


class PanelTestCase(TestCase):
    def setUp(self):
        self.bruker = lag_bruker()
        godta(self.bruker)
        self.client.force_login(self.bruker)

    def panel(self, url):
        svar = self.client.get(url)
        self.assertEqual(svar.status_code, 200)
        treff = PANEL.search(svar.content.decode())
        self.assertIsNotNone(treff, f"Ingen navigasjonspanel på {url}")
        return treff.group()

    def lag_notat(self, emne, navn):
        return Notat.objects.create(
            emne=emne,
            fil=f"notater/{self.bruker.pk}/{navn}.pdf",
            originalnavn=f"{navn}.pdf",
            navn=navn,
            filtype="pdf",
            storrelse=1,
        )


class NotatsideTest(PanelTestCase):
    """Notatside, Hoppe og Andres data."""

    def setUp(self):
        super().setUp()
        self.kjede = lag_kjede(self.bruker, "HTML")
        self.emne = self.kjede[Emne]
        self.notat = self.kjede[Notat]
        self.quiz = self.kjede[Quiz]
        self.annet_emne = Emne.objects.create(eier=self.bruker, navn="CSS")
        self.annet_notat = self.lag_notat(self.annet_emne, "flexbox")

    def test_emnet_og_notatet_er_apne_og_markert_og_notatet_viser_quizene(self):
        panel = self.panel(f"/notater/{self.notat.pk}/")
        self.assertRegex(panel, _apen(f"/emner/{self.emne.pk}/", "location"))
        self.assertRegex(panel, _apen(f"/notater/{self.notat.pk}/"))
        self.assertEqual(panel.count('aria-current="page"'), 1)
        self.assertEqual(panel.count('aria-current="location"'), 1)
        # Samme tekst som på S7, og lenken går til quizkortet.
        self.assertIn(f'<a href="/notater/{self.notat.pk}/#quiz-{self.quiz.pk}"', panel)
        self.assertIn(">Middels, 1 spørsmål</a>", panel)

    def test_alle_emnene_vises_og_resten_er_lukket(self):
        panel = self.panel(f"/notater/{self.notat.pk}/")
        self.assertRegex(panel, _lukket(f"/emner/{self.annet_emne.pk}/"))
        self.assertRegex(panel, _lukket(f"/notater/{self.annet_notat.pk}/"))
        self.assertIn("Ingen quizer ennå", panel)
        # Alfabetisk som på S3: CSS før HTML.
        self.assertLess(panel.index(">CSS</a>"), panel.index(">HTML</a>"))

    def test_hopp_til_notat_i_et_lukket_emne_apner_det_emnet(self):
        panel = self.panel(f"/notater/{self.notat.pk}/")
        self.assertIn(f'<a href="/notater/{self.annet_notat.pk}/"', panel)
        panel = self.panel(f"/notater/{self.annet_notat.pk}/")
        self.assertRegex(panel, _apen(f"/emner/{self.annet_emne.pk}/", "location"))
        self.assertRegex(panel, _apen(f"/notater/{self.annet_notat.pk}/"))
        self.assertRegex(panel, _lukket(f"/emner/{self.emne.pk}/"))

    def test_emnesiden_apner_bare_emnet(self):
        panel = self.panel(f"/emner/{self.emne.pk}/")
        self.assertRegex(panel, _apen(f"/emner/{self.emne.pk}/"))
        self.assertRegex(panel, _lukket(f"/notater/{self.notat.pk}/"))
        self.assertEqual(panel.count('aria-current="page"'), 1)
        self.assertNotIn('aria-current="location"', panel)

    def test_andres_data_vises_aldri(self):
        annen = lag_bruker("kari@eks.no")
        hennes = lag_kjede(annen, "Hemmelig emne")
        Notat.objects.filter(pk=hennes[Notat].pk).update(navn="hemmelig notat")
        panel = self.panel(f"/notater/{self.notat.pk}/")
        self.assertNotIn("Hemmelig emne", panel)
        self.assertNotIn("hemmelig notat", panel)
        self.assertNotIn(f"/emner/{hennes[Emne].pk}/", panel)


class OversiktTest(PanelTestCase):
    def test_alle_emnene_er_lukket(self):
        emne = lag_kjede(self.bruker, "HTML")[Emne]
        tomt = Emne.objects.create(eier=self.bruker, navn="Tomt")
        panel = self.panel("/")
        self.assertRegex(panel, _lukket(f"/emner/{emne.pk}/"))
        self.assertRegex(panel, _lukket(f"/emner/{tomt.pk}/"))
        self.assertNotIn("<details open", panel)
        self.assertNotIn("aria-current", panel)
        self.assertIn("Ingen notater ennå", panel)

    def test_ingen_emner(self):
        panel = self.panel("/")
        self.assertIn("Ingen emner ennå", panel)
        self.assertIn('<a href="/emner/ny/"', panel)
        self.assertIn(">Nytt emne</a>", panel)

    def test_panelet_kommer_for_main_og_etter_hopp_til_innhold(self):
        html = self.client.get("/").content.decode()
        self.assertLess(html.index("Hopp til innhold"), html.index("Emner og notater"))
        self.assertLess(html.index("Emner og notater"), html.index("<main"))
        self.assertIn('class="navpanel hidden lg:block"', html)


class OktOgJobbTest(PanelTestCase):
    """Økt eller jobb: omfanget avgjør hva som er åpent (AD-6)."""

    def setUp(self):
        super().setUp()
        self.kjede = lag_olas(self.bruker)
        self.emne = self.kjede[Emne]
        self.notat = self.kjede[Notat]

    def test_forsok_apner_emnet_og_notatet(self):
        okt = self.kjede[Okt]
        for url in (
            f"/okter/{okt.pk}/sporsmal/1/",
            f"/okter/{okt.pk}/lever/",
            f"/okter/{self.kjede['levert'].pk}/resultat/",
        ):
            with self.subTest(url=url):
                panel = self.panel(url)
                self.assertRegex(panel, _apen(f"/emner/{self.emne.pk}/", "location"))
                self.assertRegex(panel, _apen(f"/notater/{self.notat.pk}/", "location"))
                self.assertNotIn('aria-current="page"', panel)

    def test_oving_for_hele_emnet_apner_bare_emnet(self):
        sporsmal = self.kjede[Sporsmal]
        alternativer = list(sporsmal.alternativer.values_list("pk", flat=True))
        okt = Okt.objects.create(
            emne=self.emne,
            type=Okttype.OVING,
            status=Oktstatus.PABEGYNT,
            innhold=[{"sporsmal": sporsmal.pk, "alternativer": alternativer}],
        )
        panel = self.panel(f"/okter/{okt.pk}/sporsmal/1/")
        self.assertRegex(panel, _apen(f"/emner/{self.emne.pk}/", "location"))
        self.assertRegex(panel, _lukket(f"/notater/{self.notat.pk}/"))
        self.assertEqual(panel.count("aria-current"), 1)

    def test_jobb_apner_emnet_og_notatet(self):
        jobb = Genereringsjobb.objects.create(
            notat=self.notat, vanskelighetsgrad="lett", antall=5
        )
        panel = self.panel(f"/jobber/{jobb.pk}/")
        self.assertRegex(panel, _apen(f"/emner/{self.emne.pk}/", "location"))
        self.assertRegex(panel, _apen(f"/notater/{self.notat.pk}/", "location"))


class UndersiderTest(PanelTestCase):
    """Sidene under et emne eller et notat: det man står under, er åpent og har `location`."""

    def setUp(self):
        super().setUp()
        self.kjede = lag_olas(self.bruker)
        self.emne = self.kjede[Emne]
        self.notat = self.kjede[Notat]
        self.emne_url = f"/emner/{self.emne.pk}/"
        self.notat_url = f"/notater/{self.notat.pk}/"

    def _sjekk(self, panel, med_notat):
        self.assertRegex(panel, _apen(self.emne_url, "location"))
        if med_notat:
            self.assertRegex(panel, _apen(self.notat_url, "location"))
        else:
            self.assertRegex(panel, _lukket(self.notat_url))
        self.assertNotIn('aria-current="page"', panel)

    def test_sider_som_vises_med_get(self):
        # Det leverte forsøket i `lag_olas` har ett feil svar, som kan meldes.
        levert = self.kjede["levert"]
        for url, med_notat in (
            (f"{self.emne_url}last-opp/", False),
            (f"{self.emne_url}slett/", False),
            (f"{self.notat_url}slett/", True),
            (f"/quizer/{self.kjede[Quiz].pk}/slett/", True),
            (f"/okter/{levert.pk}/meld/1/", True),
        ):
            with self.subTest(url=url):
                self._sjekk(self.panel(url), med_notat)

    def test_nytt_navn_med_feil_vises_med_panelet(self):
        for url, med_notat in (
            (f"{self.emne_url}navn/", False),
            (f"{self.notat_url}navn/", True),
        ):
            with self.subTest(url=url):
                svar = self.client.post(url, {"navn": ""})
                self.assertEqual(svar.status_code, 200)
                self._sjekk(PANEL.search(svar.content.decode()).group(), med_notat)

    def test_ov_pa_feil_bare_post_som_sender_videre(self):
        """`ov_pa_feil` og `ov_pa_feil_emne` sender alltid videre, så context processoren testes direkte."""
        for url, forventet in (
            (f"{self.emne_url}ov/", (self.emne.pk, None)),
            (f"{self.notat_url}ov/", (self.emne.pk, self.notat.pk)),
        ):
            with self.subTest(url=url):
                request = RequestFactory().post(url)
                request.user = self.bruker
                request.resolver_match = resolve(url)
                nav = navigasjon(request)["navigasjon"]
                self.assertEqual((nav.aktivt_emne, nav.aktivt_notat), forventet)
                (emne,) = nav.emner
                self.assertEqual(emne.aria_current, "location")
                (notat,) = emne.notater.all()
                self.assertEqual(notat.aria_current, "location" if forventet[1] else "")

    def test_slett_quiz_for_andres_eller_slettet_quiz_apner_ingenting(self):
        """S13c gir 404 for disse, så context processoren testes direkte (FR-34, AD-8)."""
        annens = lag_kjede(lag_bruker("annen@eks.no"), "Annens")[Quiz]
        slettet = Quiz.objects.create(
            notat=self.notat,
            jobb=Genereringsjobb.objects.create(
                notat=self.notat, vanskelighetsgrad="lett", antall=5
            ),
            vanskelighetsgrad="lett",
            sprak="nb",
            modell="claude-test",
            prompt_versjon="1",
        )
        slettet_pk = slettet.pk
        Quiz.objects.filter(pk=slettet_pk).delete()
        for pk in (annens.pk, slettet_pk):
            with self.subTest(pk=pk):
                url = f"/quizer/{pk}/slett/"
                request = RequestFactory().get(url)
                request.user = self.bruker
                request.resolver_match = resolve(url)
                nav = navigasjon(request)["navigasjon"]
                self.assertEqual((nav.aktivt_emne, nav.aktivt_notat), (None, None))
                (emne,) = nav.emner
                self.assertEqual(emne.aria_current, "")
                self.assertEqual(self.client.get(url).status_code, 404)


class SkjultTest(TestCase):
    """Utlogget, S1b og S15 uten innlogging: ikke noe panel og ingen spørringer for panelet."""

    def test_utlogget_har_ikke_panel_og_ingen_sporringer(self):
        for url in ("/logg-inn/", "/registrer/", "/personvern/"):
            with self.subTest(url=url):
                with CaptureQueriesContext(connection) as sporringer:
                    html = self.client.get(url).content.decode()
                self.assertNotIn("Emner og notater", html)
                self.assertFalse(
                    [s for s in sporringer if "studier_" in s["sql"]],
                    "Panelet hentet data for en utlogget bruker",
                )

    def test_s1b_har_ikke_panel(self):
        bruker = lag_bruker()
        lag_kjede(bruker)
        self.client.force_login(bruker)
        svar = self.client.get("/vilkar/")
        self.assertEqual(svar.status_code, 200)
        self.assertNotIn("Emner og notater", svar.content.decode())

    def test_s15_innlogget_uten_godtatte_vilkar_har_ikke_panel(self):
        bruker = lag_bruker()
        lag_kjede(bruker)
        self.client.force_login(bruker)
        svar = self.client.get("/personvern/")
        self.assertEqual(svar.status_code, 200)
        self.assertNotIn("Emner og notater", svar.content.decode())

    def test_s15_innlogget_har_panel(self):
        bruker = lag_bruker()
        godta(bruker)
        self.client.force_login(bruker)
        self.assertIn(
            "Emner og notater", self.client.get("/personvern/").content.decode()
        )


class SporringerTest(TestCase):
    """Et fast antall spørringer, uansett hvor mange emner, notater og quizer."""

    def setUp(self):
        self.bruker = lag_bruker()
        self.bruker.vilkar_godtatt = timezone.now()

    def _kontekst(self, url):
        request = RequestFactory().get(url)
        request.user = self.bruker
        request.resolver_match = resolve(url)
        return navigasjon(request)

    def _les_alt(self, kontekst):
        """Alt malen leser: emnene, notatene, quizene og antallet spørsmål."""
        return [
            (emne.aktiv, notat.aktiv, quiz.antall_sporsmal)
            for emne in kontekst["navigasjon"].emner
            for notat in emne.notater.all()
            for quiz in notat.quizer.all()
        ]

    def test_tre_sporringer_uansett_antall(self):
        lag_kjede(self.bruker, "Ett")
        with self.assertNumQueries(3):
            self._les_alt(self._kontekst("/"))
        for navn in ("To", "Tre", "Fire"):
            lag_kjede(self.bruker, navn)
        with self.assertNumQueries(3):
            self._les_alt(self._kontekst("/"))

    def test_en_sporring_til_for_okt_og_jobb(self):
        kjede = lag_kjede(self.bruker)
        for url in (
            f"/okter/{kjede[Okt].pk}/resultat/",
            f"/jobber/{kjede[Genereringsjobb].pk}/",
        ):
            with self.subTest(url=url), self.assertNumQueries(4):
                self._les_alt(self._kontekst(url))

    def test_lat_ingen_sporringer_for_panelet_brukes(self):
        lag_kjede(self.bruker)
        with self.assertNumQueries(0):
            self._kontekst("/")

    def test_utlogget_far_ikke_panel(self):
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        request.resolver_match = resolve("/")
        with self.assertNumQueries(0):
            self.assertEqual(navigasjon(request), {"vis_navigasjon": False})


class SokTest(PanelTestCase):
    """Søkefeltet i panelet (spec-sok-i-navigasjonspanelet). Filtreringen testes i nettleseren."""

    @property
    def skript(self):
        return f'<script src="{static("js/navsok.js")}" defer></script>'

    def test_feltet_er_skjult_til_skriptet_viser_det(self):
        lag_kjede(self.bruker, "HTML")
        panel = self.panel("/")
        self.assertRegex(panel, r'<div class="navsok" data-navsok-boks hidden>')
        self.assertRegex(
            panel,
            r'<label for="navsok"[^>]*>Søk i emner og notater</label>\s*'
            r'<input id="navsok" type="search"',
        )
        self.assertIn(
            '<p id="navsok-status" class="navsok-status" aria-live="polite">', panel
        )
        # Feltet står over emnelista.
        self.assertLess(panel.index('id="navsok"'), panel.index('data-navsok="emne"'))

    def test_emner_notater_og_quizer_er_merket_for_skriptet(self):
        lag_kjede(self.bruker, "HTML")
        panel = self.panel("/")
        for type_ in ("emne", "notat", "quiz"):
            with self.subTest(type_=type_):
                self.assertIn(f'data-navsok="{type_}"', panel)

    def test_ingen_emner_gir_ikke_sokefelt(self):
        panel = self.panel("/")
        self.assertNotIn('id="navsok"', panel)
        self.assertIn("Ingen emner ennå", panel)

    def test_skriptet_lastes_bare_med_panelet(self):
        self.assertIn(self.skript, self.client.get("/").content.decode())
        self.client.logout()
        self.assertNotIn(self.skript, self.client.get("/logg-inn/").content.decode())
        self.client.force_login(lag_bruker("ny@eks.no"))
        self.assertNotIn(self.skript, self.client.get("/vilkar/").content.decode())
