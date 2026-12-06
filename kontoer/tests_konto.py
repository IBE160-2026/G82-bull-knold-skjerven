"""Tester for kontosiden S17 og S18 (FR-37, FR-38), én per rad i I/O-matrisen i
spec-endre-passord-og-slette-konto."""

import re
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.test import Client, TestCase, override_settings

from farequiz import feilmeldinger
from kontoer import testbruker
from studier.models import (
    Alternativ,
    Emne,
    Feilbankrad,
    Genereringsjobb,
    Notat,
    Okt,
    Quiz,
    Sammendrag,
    Sporsmal,
    Svar,
    Zipopplasting,
)
from studier.services import emner
from studier.services.sletting import slett_bruker
from studier.tests.fabrikk import godta, lag_bruker, lag_kjede

Bruker = get_user_model()
PASSORD = "hemmelig-passord"
NYTT = "et-nytt-passord"

STUDIEMODELLER = (
    Emne,
    Notat,
    Genereringsjobb,
    Quiz,
    Sporsmal,
    Alternativ,
    Okt,
    Svar,
    Feilbankrad,
    Sammendrag,
    Zipopplasting,
)

STI_TIL_EIER = {
    Emne: "eier",
    Notat: "emne__eier",
    Genereringsjobb: "notat__emne__eier",
    Quiz: "notat__emne__eier",
    Sporsmal: "quiz__notat__emne__eier",
    Alternativ: "sporsmal__quiz__notat__emne__eier",
    Okt: "emne__eier",
    Svar: "okt__emne__eier",
    Feilbankrad: "sporsmal__quiz__notat__emne__eier",
    Sammendrag: "notat__emne__eier",
    Zipopplasting: "emne__eier",
}


def _rader_for(bruker_pk):
    return {
        modell.__name__: modell.objects.filter(
            **{f"{STI_TIL_EIER[modell]}_id": bruker_pk}
        ).count()
        for modell in STUDIEMODELLER
    }


def _meldinger(svar):
    return [str(m) for m in get_messages(svar.wsgi_request)]


class KontoTestCase(TestCase):
    def setUp(self):
        self.bruker = lag_bruker("ola@eks.no")
        godta(self.bruker)
        self.client.force_login(self.bruker)


class KontosideTest(KontoTestCase):
    def test_s17_viser_epost_skjema_og_slett(self):
        svar = self.client.get("/konto/")
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn("<title>Konto – FåreQuiz</title>", html)
        self.assertIn("ola@eks.no", html)
        self.assertIn('action="/konto/passord/"', html)
        for felt in ("navaerende-passord", "nytt-passord", "gjenta-passord"):
            self.assertIn(f'<label for="{felt}"', html)
        self.assertIn('autocomplete="current-password"', html)
        self.assertEqual(html.count('autocomplete="new-password"'), 2)
        self.assertRegex(
            html,
            r'<a href="/konto/slett/" class="[^"]*border-error[^"]*">Slett konto</a>',
        )
        self.assertIn(
            '<h2 id="slett-tittel" class="text-xl font-semibold">Slett konto</h2>', html
        )
        self.assertIn("Sletter alt innholdet ditt. Kan ikke angres.", html)
        self.assertNotIn('role="alert"', html)
        self.assertNotIn(feilmeldinger.TESTBRUKER_LAST, html)

    def test_menyen_har_konto_og_markerer_s17(self):
        html = self.client.get("/").content.decode()
        meny = re.search(
            r'<nav aria-label="Hovedmeny".*?</nav>', html, re.DOTALL
        ).group()
        self.assertIn('<a href="/konto/" class="', meny)
        self.assertRegex(meny, r'>Konto</a>\s*<a href="/personvern/"')

        html = self.client.get("/konto/").content.decode()
        meny = re.search(
            r'<nav aria-label="Hovedmeny".*?</nav>', html, re.DOTALL
        ).group()
        self.assertEqual(meny.count('aria-current="page"'), 1)
        self.assertRegex(
            meny, r'aria-current="page" class="[^"]*border-l-4[^"]*">Konto</a>'
        )


class TestbrukerTest(TestCase):
    """Testbrukeren fra S1 deles av alle som tester appen (FR-28, FR-37, FR-38)."""

    def setUp(self):
        self.sensor = lag_bruker(testbruker.EPOST)
        godta(self.sensor)
        self.client.force_login(self.sensor)

    def test_s17_viser_merknad_uten_skjemaer(self):
        html = self.client.get("/konto/").content.decode()
        self.assertIn(feilmeldinger.TESTBRUKER_LAST, html)
        self.assertNotIn('<form method="post" action="/konto/passord/"', html)
        self.assertNotIn('href="/konto/slett/"', html)

    def test_passordet_kan_ikke_endres(self):
        svar = self.client.post(
            "/konto/passord/",
            {"old_password": PASSORD, "new_password1": NYTT, "new_password2": NYTT},
        )
        self.assertRedirects(svar, "/konto/", fetch_redirect_response=False)
        self.assertEqual(_meldinger(svar), [feilmeldinger.TESTBRUKER_LAST])
        self.sensor.refresh_from_db()
        self.assertTrue(self.sensor.check_password(PASSORD))


class UtenGodtatteVilkarTest(TestCase):
    """Kontoen kan slettes selv om vilkårene ikke er godtatt (FR-38, AD-23)."""

    def setUp(self):
        self.bruker = lag_bruker()
        self.client.force_login(self.bruker)

    def test_s17_og_s18_vises_og_kontoen_kan_slettes(self):
        self.assertEqual(self.client.get("/konto/").status_code, 200)
        self.assertEqual(self.client.get("/konto/slett/").status_code, 200)
        svar = self.client.post("/konto/slett/", {"passord": PASSORD})
        self.assertRedirects(svar, "/logg-inn/", fetch_redirect_response=False)
        self.assertFalse(Bruker.objects.filter(pk=self.bruker.pk).exists())

    def test_andre_sider_sender_fortsatt_til_vilkarene(self):
        svar = self.client.post(
            "/konto/passord/",
            {"old_password": PASSORD, "new_password1": NYTT, "new_password2": NYTT},
        )
        self.assertRedirects(svar, "/vilkar/", fetch_redirect_response=False)
        self.bruker.refresh_from_db()
        self.assertTrue(self.bruker.check_password(PASSORD))


class EndrePassordTest(KontoTestCase):
    url = "/konto/passord/"

    def _post(self, gammelt=PASSORD, nytt=NYTT, gjenta=None):
        return self.client.post(
            self.url,
            {
                "old_password": gammelt,
                "new_password1": nytt,
                "new_password2": nytt if gjenta is None else gjenta,
            },
        )

    def _passordet_er_uendret(self):
        self.bruker.refresh_from_db()
        self.assertTrue(self.bruker.check_password(PASSORD))

    def test_endre_passord_holder_brukeren_innlogget(self):
        svar = self._post()
        self.assertRedirects(svar, "/konto/", fetch_redirect_response=False)
        self.bruker.refresh_from_db()
        self.assertTrue(self.bruker.check_password(NYTT))
        self.assertFalse(self.bruker.check_password(PASSORD))
        # Sesjonen er oppdatert, så brukeren er fortsatt innlogget.
        svar = self.client.get("/konto/")
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertRegex(
            html,
            r'<p role="status" tabindex="-1" autofocus [^>]*>Passordet er endret\.</p>',
        )
        # Meldingen vises bare én gang.
        self.assertNotIn(
            "Passordet er endret.", self.client.get("/konto/").content.decode()
        )

    def test_andre_okter_logges_ut(self):
        annen = Client()
        annen.force_login(self.bruker)
        self._post()
        self.assertEqual(annen.get("/konto/").status_code, 302)

    def test_feil_gammelt_passord(self):
        svar = self._post(gammelt="feil-passord")
        self.assertEqual(svar.status_code, 200)
        self._passordet_er_uendret()
        html = svar.content.decode()
        self.assertIn(
            f'<li id="feil-navaerende">{feilmeldinger.FEIL_NAVAERENDE_PASSORD}</li>',
            html,
        )
        self.assertRegex(html, r'id="feil" role="alert" tabindex="-1" autofocus')
        self.assertRegex(
            html,
            r'id="navaerende-passord"[^>]*aria-describedby="feil-navaerende" aria-invalid="true"',
        )

    def test_nye_passord_ulike(self):
        svar = self._post(gjenta="et-annet-passord")
        self.assertEqual(svar.status_code, 200)
        self._passordet_er_uendret()
        html = svar.content.decode()
        self.assertIn(
            f'<li id="feil-gjenta">{feilmeldinger.PASSORDENE_ULIKE}</li>', html
        )
        self.assertRegex(
            html,
            r'id="gjenta-passord"[^>]*aria-describedby="feil-gjenta" aria-invalid="true"',
        )
        self.assertNotIn('id="feil-nytt"', html)

    def test_svakt_nytt_passord(self):
        svar = self._post(nytt="kort")
        self.assertEqual(svar.status_code, 200)
        self._passordet_er_uendret()
        html = svar.content.decode()
        self.assertIn(f'<li id="feil-nytt">{feilmeldinger.FOR_KORT_PASSORD}</li>', html)
        self.assertRegex(
            html,
            r'id="nytt-passord"[^>]*aria-describedby="feil-nytt hint-nytt"\s+aria-invalid="true"',
        )

    def test_tomme_felt(self):
        svar = self._post(gammelt="", nytt="", gjenta="")
        self.assertEqual(svar.status_code, 200)
        self._passordet_er_uendret()
        html = svar.content.decode()
        for tekst in (
            feilmeldinger.SKRIV_PASSORDET,
            feilmeldinger.SKRIV_NYTT_PASSORD,
            feilmeldinger.GJENTA_PASSORDET,
        ):
            self.assertIn(tekst, html)
        self.assertNotIn(feilmeldinger.FOR_KORT_PASSORD, html)

    def test_nytt_passord_likt_det_navaerende(self):
        svar = self._post(nytt=PASSORD)
        self.assertEqual(svar.status_code, 200)
        self._passordet_er_uendret()
        self.assertIn(
            f'<li id="feil-nytt">{feilmeldinger.SAMME_PASSORD}</li>',
            svar.content.decode(),
        )

    def test_feil_viser_konto_som_aktiv_i_menyen(self):
        html = self._post(gammelt="feil-passord").content.decode()
        meny = re.search(
            r'<nav aria-label="Hovedmeny".*?</nav>', html, re.DOTALL
        ).group()
        self.assertRegex(
            meny, r'aria-current="page" class="[^"]*border-l-4[^"]*">Konto</a>'
        )

    def test_get_sender_til_konto(self):
        svar = self.client.get(self.url)
        self.assertRedirects(svar, "/konto/", fetch_redirect_response=False)
        self._passordet_er_uendret()

    def test_uten_csrf_gir_403(self):
        klient = Client(enforce_csrf_checks=True)
        klient.force_login(self.bruker)
        svar = klient.post(
            self.url,
            {"old_password": PASSORD, "new_password1": NYTT, "new_password2": NYTT},
        )
        self.assertEqual(svar.status_code, 403)
        self._passordet_er_uendret()


class SlettKontoTest(KontoTestCase):
    url = "/konto/slett/"

    def setUp(self):
        super().setUp()
        media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media, ignore_errors=True)
        innstillinger = override_settings(MEDIA_ROOT=media)
        innstillinger.enable()
        self.addCleanup(innstillinger.disable)
        self.media = Path(media)

        self.olas = lag_kjede(self.bruker, "HTML", zip=True)
        lag_kjede(self.bruker, "CSS")
        self.ola_fil = self._lag_fil(self.olas[Notat])

        self.kari = lag_bruker("kari@eks.no")
        godta(self.kari)
        self.karis = lag_kjede(self.kari, "Databaser", zip=True)
        # Karis notat får sin egen fil, så det ikke deler sti med Olas.
        Notat.objects.filter(pk=self.karis[Notat].pk).update(
            fil=f"notater/{self.kari.pk}/kari.pdf"
        )
        self.karis[Notat].refresh_from_db()
        self.kari_fil = self._lag_fil(self.karis[Notat])
        self.kari_rader = _rader_for(self.kari.pk)

    def _lag_fil(self, notat):
        sti = self.media / notat.fil.name
        sti.parent.mkdir(parents=True, exist_ok=True)
        sti.write_bytes(b"%PDF-1.4 test")
        return sti

    def _ingenting_er_slettet(self):
        self.assertTrue(Bruker.objects.filter(pk=self.bruker.pk).exists())
        self.assertEqual(Emne.objects.filter(eier=self.bruker).count(), 2)
        self.assertTrue(self.ola_fil.exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_s18_viser_hva_som_slettes_og_avbryt_for_slett(self):
        svar = self.client.get(self.url)
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn("<title>Slett konto – FåreQuiz</title>", html)
        for tekst in (
            "alle emnene",
            "notatene med filene",
            "quizene",
            "historikken",
            "sammendragene",
            "ZIP-opplastingene",
            "Det kan ikke angres.",
        ):
            self.assertIn(tekst, html)
        self.assertIn('autocomplete="current-password"', html)
        avbryt = html.index(">Avbryt</a>")
        slett = html.index(">Slett kontoen og alt innhold</button>")
        self.assertLess(avbryt, slett)
        self.assertIn('<a href="/konto/" class="', html)
        self._ingenting_er_slettet()

    def test_slette_konto(self):
        with self.captureOnCommitCallbacks(execute=True):
            svar = self.client.post(self.url, {"passord": PASSORD})
        self.assertRedirects(svar, "/logg-inn/", fetch_redirect_response=False)
        self.assertEqual(
            list(Bruker.objects.values_list("pk", flat=True)), [self.kari.pk]
        )
        # Alle radene som er igjen, er Karis.
        self.assertEqual(
            {m.__name__: m.objects.count() for m in STUDIEMODELLER}, self.kari_rader
        )
        self.assertFalse(self.ola_fil.exists())
        self.assertTrue(self.kari_fil.exists())
        self.assertNotIn("_auth_user_id", self.client.session)

        # S1 viser meldingen én gang.
        svar = self.client.get("/logg-inn/")
        self.assertRegex(
            svar.content.decode(),
            r'<p role="status" tabindex="-1" autofocus [^>]*>Kontoen er slettet\.</p>',
        )
        self.assertNotIn(
            "Kontoen er slettet.", self.client.get("/logg-inn/").content.decode()
        )
        # Sider som krever innlogging, sender til S1.
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_andre_brukere_rores_ikke(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(self.url, {"passord": PASSORD})
        self.assertTrue(Bruker.objects.filter(pk=self.kari.pk).exists())
        self.assertEqual(_rader_for(self.kari.pk), self.kari_rader)
        self.assertTrue(all(self.kari_rader.values()))
        self.assertTrue(self.kari_fil.exists())

    def test_filene_slettes_bare_etter_commit(self):
        with self.captureOnCommitCallbacks(execute=False) as tilbakekall:
            slett_bruker(self.bruker)
        self.assertFalse(Bruker.objects.filter(pk=self.bruker.pk).exists())
        self.assertTrue(self.ola_fil.exists())
        self.assertTrue(tilbakekall)
        for kall in tilbakekall:
            kall()
        self.assertFalse(self.ola_fil.exists())
        self.assertTrue(self.kari_fil.exists())

    def test_feil_underveis_sletter_ingenting(self):
        ekte = emner.slett_emne
        kall = []

        def feiler_andre_gang(emne):
            kall.append(emne.pk)
            if len(kall) == 2:
                raise RuntimeError("feil underveis")
            ekte(emne)

        with (
            mock.patch.object(emner, "slett_emne", side_effect=feiler_andre_gang),
            self.captureOnCommitCallbacks(execute=False) as tilbakekall,
            self.assertRaises(RuntimeError),
        ):
            slett_bruker(self.bruker)
        self.assertEqual(len(kall), 2)
        self.assertEqual(tilbakekall, [])
        self.assertTrue(Bruker.objects.filter(pk=self.bruker.pk).exists())
        self.assertEqual(Emne.objects.filter(eier=self.bruker).count(), 2)
        self.assertTrue(all(_rader_for(self.bruker.pk).values()))
        self.assertTrue(self.ola_fil.exists())

    def test_notat_lagt_til_underveis_slettes_med_fila(self):
        """Et notat som kommer til mens emnene slettes, slettes med brukeren, og fila etter commit."""
        ekte = emner.slett_emne
        nytt = {}

        def legg_til_notat(emne):
            ekte(emne)
            if not nytt:
                annet = Emne.objects.create(eier=self.bruker, navn="Nytt underveis")
                nytt["notat"] = Notat.objects.create(
                    emne=annet,
                    fil=f"notater/{self.bruker.pk}/ny.pdf",
                    originalnavn="ny.pdf",
                    navn="ny",
                    filtype="pdf",
                    storrelse=10,
                )
                nytt["fil"] = self._lag_fil(nytt["notat"])

        # Løkka i `slett_bruker` har alt hentet emnene, så det nye emnet er ikke med i den.
        with (
            mock.patch.object(emner, "slett_emne", side_effect=legg_til_notat),
            self.captureOnCommitCallbacks(execute=True),
        ):
            slett_bruker(self.bruker)
        self.assertEqual(Emne.objects.filter(navn="Nytt underveis").count(), 0)
        self.assertFalse(Bruker.objects.filter(pk=self.bruker.pk).exists())
        self.assertFalse(Notat.objects.filter(pk=nytt["notat"].pk).exists())
        self.assertFalse(nytt["fil"].exists())
        self.assertTrue(self.kari_fil.exists())

    def test_testbrukeren_kan_ikke_slettes(self):
        sensor = lag_bruker(testbruker.EPOST)
        godta(sensor)
        for metode in ("get", "post"):
            with self.subTest(metode=metode):
                klient = Client()
                klient.force_login(sensor)
                svar = getattr(klient, metode)(
                    self.url, {"passord": "hemmelig-passord"}
                )
                self.assertRedirects(svar, "/konto/", fetch_redirect_response=False)
                self.assertEqual(_meldinger(svar), [feilmeldinger.TESTBRUKER_LAST])
                self.assertTrue(Bruker.objects.filter(pk=sensor.pk).exists())

    def test_feil_passord_sletter_ingenting(self):
        for passord in ("feil-passord", ""):
            with self.subTest(passord=passord):
                with self.captureOnCommitCallbacks(execute=True):
                    svar = self.client.post(self.url, {"passord": passord})
                self.assertEqual(svar.status_code, 200)
                self._ingenting_er_slettet()
                self.assertEqual(_meldinger(svar), [])
                html = svar.content.decode()
                self.assertRegex(
                    html, r'id="feil" role="alert" tabindex="-1" autofocus'
                )
                self.assertRegex(
                    html,
                    r'id="passord"[^>]*aria-describedby="feil-passord" aria-invalid="true"',
                )
                tekst = (
                    feilmeldinger.SLETT_FEIL_PASSORD
                    if passord
                    else feilmeldinger.SLETT_SKRIV_PASSORDET
                )
                self.assertIn(f'<p id="feil-passord">{tekst}</p>', html)

    def test_uten_csrf_gir_403(self):
        klient = Client(enforce_csrf_checks=True)
        klient.force_login(self.bruker)
        svar = klient.post(self.url, {"passord": PASSORD})
        self.assertEqual(svar.status_code, 403)
        self._ingenting_er_slettet()

    def test_put_gir_405(self):
        self.assertEqual(self.client.put(self.url).status_code, 405)
        self._ingenting_er_slettet()


class UtloggetTest(TestCase):
    def test_sendes_til_innlogging_og_ingenting_endres(self):
        bruker = lag_bruker()
        godta(bruker)
        for sti in ("/konto/", "/konto/passord/", "/konto/slett/"):
            with self.subTest(sti=sti):
                for svar in (
                    self.client.get(sti),
                    self.client.post(
                        sti,
                        {
                            "passord": PASSORD,
                            "old_password": PASSORD,
                            "new_password1": NYTT,
                            "new_password2": NYTT,
                        },
                    ),
                ):
                    self.assertEqual(svar.status_code, 302)
                    self.assertTrue(svar["Location"].startswith("/logg-inn/?next="))
        bruker.refresh_from_db()
        self.assertTrue(bruker.check_password(PASSORD))
