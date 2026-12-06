"""Tester for å slette en enkelt quiz (FR-34, AD-14, AD-16), én per rad i I/O-matrisen i spec-slette-en-quiz."""

import re
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from django.template.defaultfilters import date as datofilter
from django.utils import timezone, translation

from studier.models import (
    Alternativ,
    Emne,
    Feilbankrad,
    Genereringsjobb,
    Jobbstatus,
    Notat,
    Okt,
    Oktstatus,
    Okttype,
    Quiz,
    Sporsmal,
    Svar,
    Zipopplasting,
)
from studier.services import dekningsgrad
from studier.services.notater import last_opp
from studier.services.okter import lagre_svar, lever_okt, start_eller_fortsett_okt
from studier.services.sletting import slett_quiz
from studier.tests.fabrikk import godta, lag_bruker, lag_kjede
from studier.tests.test_generering import _quiz_json, _raatt
from studier.tests.test_okter import OktTestCase
from studier.tests.test_slett_emne import MedFilerTestCase, _innlogget

# Hele <p>-taggen for statusmeldingen (partials/meldinger.html).
MELDING = re.compile(r'<p role="status"[^>]*>([^<]*)</p>')


def _laget(quiz):
    """Datoen quizen ble laget, som på S7 og S13c, for eksempel «3. desember 2026»."""
    with translation.override("nb"):
        return datofilter(timezone.localtime(quiz.opprettet), "j. F Y")


def _rader_i(quiz_pk):
    """Antall rader per modell som hører til quizen med denne pk-en."""
    return {
        Quiz: Quiz.objects.filter(pk=quiz_pk).count(),
        Sporsmal: Sporsmal.objects.filter(quiz_id=quiz_pk).count(),
        Alternativ: Alternativ.objects.filter(sporsmal__quiz_id=quiz_pk).count(),
        Okt: Okt.objects.filter(quiz_id=quiz_pk).count(),
        Svar: Svar.objects.filter(sporsmal__quiz_id=quiz_pk).count(),
        Feilbankrad: Feilbankrad.objects.filter(sporsmal__quiz_id=quiz_pk).count(),
    }


def _alt_om(quiz_pk):
    """Alle radene som hører til quizen, med verdiene. Viser om noe er endret."""
    return {
        "quiz": list(Quiz.objects.filter(pk=quiz_pk).values()),
        "sporsmal": list(
            Sporsmal.objects.filter(quiz_id=quiz_pk).order_by("pk").values()
        ),
        "forsok": list(Okt.objects.filter(quiz_id=quiz_pk).order_by("pk").values()),
        "svar": list(
            Svar.objects.filter(sporsmal__quiz_id=quiz_pk).order_by("pk").values()
        ),
        "feilbank": list(
            Feilbankrad.objects.filter(sporsmal__quiz_id=quiz_pk)
            .order_by("pk")
            .values()
        ),
    }


class SlettQuizTestCase(OktTestCase):
    """Quiz A (`self.quiz`) og B på notatet, og quiz C på et annet notat i emnet. Fem spørsmål hver."""

    def setUp(self):
        super().setUp()
        self.quiz_b = self._quiz(
            self.notat,
            antall=5,
            raatt=_raatt(5, _quiz_json(5).replace("Spørsmål", "B-spørsmål")),
        )
        self.notat_c = last_opp(
            self.emne, SimpleUploadedFile("c.txt", b"Notat C."), self.bruker
        )
        self.quiz_c = self._quiz(
            self.notat_c,
            antall=5,
            raatt=_raatt(5, _quiz_json(5).replace("Spørsmål", "C-spørsmål")),
        )
        self.a = list(self.quiz.sporsmal.order_by("id"))
        self.b = list(self.quiz_b.sporsmal.order_by("id"))
        self.c = list(self.quiz_c.sporsmal.order_by("id"))
        self.url = f"/quizer/{self.quiz.pk}/slett/"
        self.fil = self.media / self.notat.fil.name

    def _lever_forsok(self, quiz, riktig=True):
        okt = start_eller_fortsett_okt(quiz)
        self._svar_alle(okt, riktig)
        lever_okt(okt)
        return okt

    def _svar_alle(self, okt, riktig=True):
        for rad in okt.innhold:
            s = Sporsmal.objects.get(pk=rad["sporsmal"])
            lagre_svar(okt, s, s.alternativer.filter(er_riktig=riktig).first())

    def _apne(self, *sporsmal):
        """Åpne feilbankrader for spørsmålene, i stigende tid."""
        start = timezone.now() - timedelta(hours=1)
        for i, s in enumerate(sporsmal):
            rad = Feilbankrad.objects.create(sporsmal=s)
            Feilbankrad.objects.filter(pk=rad.pk).update(
                opprettet=start + timedelta(minutes=i)
            )

    def _slett(self, follow=False):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(self.url, follow=follow)


class VisSlettesidenTest(SlettQuizTestCase):
    def test_s13c_viser_hva_som_slettes_og_knapper_i_riktig_rekkefolge(self):
        svar = self.client.get(self.url)
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn("Slette quizen «Middels, 5 spørsmål»?", html)
        self.assertIn("fra notatet «notat»", html)
        self.assertIn(f"Laget {_laget(self.quiz)} fra notatet «notat»", html)
        # Uten forsøk, feilbank og øving nevnes bare quizen og spørsmålene.
        self.assertIn(
            "Dette sletter quizen med de 5 spørsmålene. Notatet og de andre "
            "quizene påvirkes ikke. Det kan ikke angres.",
            html,
        )
        self.assertNotIn("historikken", html[html.index("<main") :])
        self.assertNotIn("feilbanken", html)
        self.assertEqual(html.count("<h1"), 1)
        self.assertNotIn("<dialog", html)
        avbryt = html.index(">Avbryt</a>")
        skjema = html.index(f'<form method="post" action="{self.url}"')
        fareknapp = html.index(">Slett quizen</button>")
        self.assertLess(avbryt, skjema)
        self.assertLess(skjema, fareknapp)
        self.assertIn("bg-error", html[skjema:fareknapp])
        self.assertIn("csrfmiddlewaretoken", html[skjema:fareknapp])
        avbryt_lenke = html[html.rindex("<a ", 0, avbryt) : avbryt]
        self.assertIn(f'href="/notater/{self.notat.pk}/"', avbryt_lenke)
        self.assertIsNone(re.search(r'tabindex="[1-9]', html))
        self.assertIn("<title>Slett quiz – notat – FåreQuiz</title>", html)

    def test_teksten_folger_forsokene_og_feilbanken(self):
        feilbank = "Spørsmålene fjernes også fra feilbanken og fra «Øv på feil»."
        self._lever_forsok(self.quiz)
        html = self.client.get(self.url).content.decode()
        self.assertIn(
            "Dette sletter quizen med de 5 spørsmålene og historikken for quizen "
            "med 1 levert forsøk.",
            html,
        )
        self.assertNotIn(feilbank, html)
        self._lever_forsok(self.quiz, riktig=False)
        start_eller_fortsett_okt(self.quiz)
        html = self.client.get(self.url).content.decode()
        self.assertIn(
            "Dette sletter quizen med de 5 spørsmålene, historikken for quizen "
            "med 2 leverte forsøk og forsøket som er påbegynt.",
            html,
        )
        # Feilsvarene ligger i feilbanken.
        self.assertIn(feilbank, html)

    def test_bare_pabegynt_forsok(self):
        start_eller_fortsett_okt(self.quiz)
        html = self.client.get(self.url).content.decode()
        self.assertIn(
            "Dette sletter quizen med de 5 spørsmålene og forsøket som er påbegynt.",
            html,
        )

    def test_feilbank_og_oving_nevnes_bare_nar_de_finnes(self):
        feilbank = "Spørsmålene fjernes også fra feilbanken og fra «Øv på feil»."
        # Spørsmål fra en annen quiz i feilbanken teller ikke.
        self._apne(self.b[0])
        self.assertNotIn(feilbank, self.client.get(self.url).content.decode())
        # Lært rad, men spørsmålet står i en øving som er levert.
        self._apne(self.a[0])
        okt = start_eller_fortsett_okt(notat=self.notat)
        self._svar_alle(okt)
        lever_okt(okt)
        Feilbankrad.objects.filter(sporsmal=self.a[0]).update(
            laert_tidspunkt=timezone.now()
        )
        self.assertIn(feilbank, self.client.get(self.url).content.decode())

    def test_brodsmuler_og_tilbake_til_notatet(self):
        html = self.client.get(self.url).content.decode()
        self.assertIn('aria-label="Tilbake til notat"', html)
        self.assertIn(
            f'<a href="/emner/{self.emne.pk}/" class="underline">Webutvikling</a>', html
        )
        self.assertIn(
            f'<a href="/notater/{self.notat.pk}/" class="underline">notat</a>', html
        )
        self.assertIn('<span aria-current="page">Slett quiz</span>', html)

    def test_s7_har_en_liten_slett_quiz_per_kort_etter_ta_quiz(self):
        html = self.client.get(self.notat_url).content.decode()
        html = html[html.index("<main") :]
        for quiz in (self.quiz, self.quiz_b):
            with self.subTest(quiz=quiz.pk):
                lenke_start = html.index(f'<a href="/quizer/{quiz.pk}/slett/"')
                lenke = html[lenke_start : html.index("</a>", lenke_start)]
                self.assertIn(">Slett quiz<", lenke)
                # Datoen skiller to like quizer (WCAG 2.4.4).
                self.assertIn(
                    f'<span class="sr-only"> Middels, 5 spørsmål, laget {_laget(quiz)}'
                    "</span>",
                    lenke,
                )
                # Rød kant og rød tekst, men liten og ikke fylt rød (UI-løkka).
                self.assertIn("border-error", lenke)
                self.assertIn("text-error", lenke)
                self.assertIn("text-sm", lenke)
                self.assertNotIn("bg-error", lenke)
                self.assertLess(
                    html.index(f'action="/quizer/{quiz.pk}/start/"'), lenke_start
                )

    def test_get_sletter_ingenting(self):
        self._lever_forsok(self.quiz)
        far = _alt_om(self.quiz.pk)
        with self.captureOnCommitCallbacks(execute=True) as tilbakekall:
            self.client.get(self.url)
        self.assertEqual(tilbakekall, [])
        self.assertEqual(_alt_om(self.quiz.pk), far)


class SlettTest(SlettQuizTestCase):
    def test_post_sletter_quizen_og_alt_under_den_og_sender_til_s7(self):
        self._lever_forsok(self.quiz, riktig=False)
        pabegynt = start_eller_fortsett_okt(self.quiz)
        self.assertEqual(pabegynt.status, Oktstatus.PABEGYNT)
        self.assertTrue(Feilbankrad.objects.filter(sporsmal__in=self.a).exists())
        jobb_pk = self.quiz.jobb_id
        svar = self._slett()
        self.assertRedirects(svar, self.notat_url)
        self.assertEqual(set(_rader_i(self.quiz.pk).values()), {0})
        # Notatet og fila står.
        self.assertTrue(Notat.objects.filter(pk=self.notat.pk).exists())
        self.assertTrue(self.fil.exists())
        # Jobben står, men uten teksten til quizen.
        jobb = Genereringsjobb.objects.get(pk=jobb_pk)
        self.assertEqual((jobb.status, jobb.raatt_svar), (Jobbstatus.FERDIG, ""))

    def test_s7_viser_meldingen_en_gang_og_bare_det_andre_kortet(self):
        Quiz.objects.filter(pk=self.quiz.pk).update(vanskelighetsgrad="lett")
        svar = self._slett(follow=True)
        self.assertRedirects(svar, self.notat_url)
        html = svar.content.decode()
        self.assertEqual(
            MELDING.findall(html),
            [f"Quizen «Lett, 5 spørsmål» fra {_laget(self.quiz)} er slettet."],
        )
        self.assertIn('role="status" tabindex="-1" autofocus', html)
        html = self.client.get(self.notat_url).content.decode()
        self.assertEqual(MELDING.findall(html), [])
        self.assertNotIn(f"/quizer/{self.quiz.pk}/", html)
        self.assertIn(f"/quizer/{self.quiz_b.pk}/start/", html)

    def test_tilbakerulling_beholder_radene(self):
        self._lever_forsok(self.quiz)
        far = _alt_om(self.quiz.pk)

        class Avbrutt(Exception):
            pass

        with self.captureOnCommitCallbacks(execute=True) as tilbakekall:
            try:
                with transaction.atomic():
                    slett_quiz(self.quiz)
                    raise Avbrutt
            except Avbrutt:
                pass
        self.assertEqual(tilbakekall, [])
        self.assertEqual(_alt_om(self.quiz.pk), far)

    def test_allerede_slettet_gir_404(self):
        self._slett()
        self.assertEqual(self.client.post(self.url).status_code, 404)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_tjenesten_gjor_ingenting_for_en_slettet_quiz(self):
        slett_quiz(self.quiz)
        slett_quiz(self.quiz)
        self.assertFalse(Quiz.objects.filter(pk=self.quiz.pk).exists())


class AndreQuizerTest(SlettQuizTestCase):
    def test_b_og_c_er_uendret_og_notatet_regnes_bare_av_b(self):
        self._lever_forsok(self.quiz, riktig=False)
        okt_b = self._lever_forsok(self.quiz_b, riktig=True)
        self._lever_forsok(self.quiz_c, riktig=False)
        start_eller_fortsett_okt(self.quiz_c)
        far_b, far_c = _alt_om(self.quiz_b.pk), _alt_om(self.quiz_c.pk)
        dekning_c = dekningsgrad.for_notat(self.notat_c)
        # A er feil og B riktig: halvparten av spørsmålene på nivået er dekket.
        self.assertEqual(dekningsgrad.for_notat(self.notat).total, 0.5)
        self._slett()
        self.assertEqual(_alt_om(self.quiz_b.pk), far_b)
        self.assertEqual(_alt_om(self.quiz_c.pk), far_c)
        self.assertEqual(dekningsgrad.for_notat(self.notat_c), dekning_c)
        # Notatets dekningsgrad regnes nå bare av B (AD-4).
        self.assertEqual(dekningsgrad.for_notat(self.notat).total, 1.0)
        self.assertEqual(
            self.client.get(f"/okter/{okt_b.pk}/resultat/").status_code, 200
        )


class OvingTest(SlettQuizTestCase):
    def _notatoving(self):
        okt = start_eller_fortsett_okt(notat=self.notat)
        self.assertEqual(okt.notat_id, self.notat.pk)
        return okt

    def _emneoving(self):
        okt = start_eller_fortsett_okt(emne=self.emne)
        self.assertIsNone(okt.notat_id)
        return okt

    def test_pabegynt_notatoving_beholder_bare_b_og_kan_leveres(self):
        self._apne(self.b[0], self.a[0], self.b[1], self.a[1])
        okt = self._notatoving()
        self.assertEqual(len(okt.innhold), 4)
        rad_b0, rad_b1 = okt.innhold[0], okt.innhold[2]
        lagre_svar(okt, self.b[0], self.b[0].alternativer.get(er_riktig=True))
        lagre_svar(okt, self.a[0], self.a[0].alternativer.get(er_riktig=True))
        self._slett()
        okt.refresh_from_db()
        self.assertEqual(okt.status, Oktstatus.PABEGYNT)
        self.assertEqual(okt.innhold, [rad_b0, rad_b1])
        self.assertEqual(
            list(okt.svar.values_list("sporsmal_id", flat=True)), [self.b[0].pk]
        )
        # «Fortsett» går til B[1], som nå er nr. 2.
        svar = self.client.post(f"/notater/{self.notat.pk}/ov/")
        self.assertRedirects(svar, f"/okter/{okt.pk}/sporsmal/2/")
        svar = self.client.post(
            f"/okter/{okt.pk}/sporsmal/2/",
            {
                "retning": "lever",
                "alternativ": self.b[1].alternativer.filter(er_riktig=False).first().pk,
            },
        )
        self.assertRedirects(svar, f"/okter/{okt.pk}/lever/")
        svar = self.client.post(f"/okter/{okt.pk}/lever/")
        self.assertRedirects(svar, f"/okter/{okt.pk}/resultat/")
        okt.refresh_from_db()
        self.assertEqual((okt.poengsum, okt.antall), (1, 2))

    def _levert_med(self, okt, riktige):
        for rad in okt.innhold:
            s = Sporsmal.objects.get(pk=rad["sporsmal"])
            alternativ = s.alternativer.filter(er_riktig=s.pk in riktige).first()
            lagre_svar(okt, s, alternativ)
        lever_okt(okt)
        okt.refresh_from_db()
        return okt

    def test_levert_notatoving_viser_bare_b_med_ny_poengsum(self):
        self._apne(self.b[0], self.a[0], self.a[1], self.b[1])
        okt = self._levert_med(
            self._notatoving(), {self.b[0].pk, self.a[0].pk, self.a[1].pk}
        )
        self.assertEqual((okt.poengsum, okt.antall), (3, 4))
        self._slett()
        okt.refresh_from_db()
        self.assertEqual(okt.status, Oktstatus.LEVERT)
        self.assertEqual(
            [rad["sporsmal"] for rad in okt.innhold], [self.b[0].pk, self.b[1].pk]
        )
        self.assertEqual((okt.poengsum, okt.antall), (1, 2))
        svar = self.client.get(f"/okter/{okt.pk}/resultat/")
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn("B-spørsmål 1?", html)
        self.assertIn("B-spørsmål 2?", html)
        self.assertNotIn(">Spørsmål 1?", html)
        self.assertIn("1 av 2", html)

    def test_pabegynt_emneoving_beholder_bare_c(self):
        self._apne(self.c[0], self.a[0], self.c[1])
        okt = self._emneoving()
        rad_c0, rad_c1 = okt.innhold[0], okt.innhold[2]
        self._slett()
        okt.refresh_from_db()
        self.assertEqual(okt.status, Oktstatus.PABEGYNT)
        self.assertEqual(okt.innhold, [rad_c0, rad_c1])
        self.assertEqual(
            self.client.get(f"/okter/{okt.pk}/sporsmal/2/").status_code, 200
        )

    def test_levert_emneoving_viser_bare_c_med_ny_poengsum(self):
        self._apne(self.c[0], self.a[0], self.c[1])
        okt = self._levert_med(self._emneoving(), {self.a[0].pk, self.c[1].pk})
        self.assertEqual((okt.poengsum, okt.antall), (2, 3))
        dekning_c = dekningsgrad.for_notat(self.notat_c)
        self._slett()
        okt.refresh_from_db()
        self.assertEqual(
            [rad["sporsmal"] for rad in okt.innhold], [self.c[0].pk, self.c[1].pk]
        )
        self.assertEqual((okt.poengsum, okt.antall), (1, 2))
        # Det riktige svaret på C[1] står, så dekningsgraden til C er uendret.
        self.assertEqual(dekningsgrad.for_notat(self.notat_c), dekning_c)
        svar = self.client.get(f"/okter/{okt.pk}/resultat/")
        self.assertEqual(svar.status_code, 200)
        self.assertContains(svar, "1 av 2")

    def test_ovinger_med_bare_a_slettes(self):
        self._apne(self.a[0], self.a[1])
        notatoving = self._notatoving()
        self._svar_alle(notatoving, riktig=False)
        lever_okt(notatoving)
        self._apne(self.a[2])
        emneoving = self._emneoving()
        self._slett()
        self.assertFalse(Okt.objects.filter(pk=notatoving.pk).exists())
        self.assertFalse(Okt.objects.filter(pk=emneoving.pk).exists())

    def test_ovinger_uten_a_er_uendret(self):
        self._apne(self.b[0], self.c[0])
        notatoving = self._notatoving()
        emneoving = self._emneoving()
        far = list(
            Okt.objects.filter(pk__in=[notatoving.pk, emneoving.pk])
            .order_by("pk")
            .values()
        )
        self._slett()
        self.assertEqual(
            list(
                Okt.objects.filter(pk__in=[notatoving.pk, emneoving.pk])
                .order_by("pk")
                .values()
            ),
            far,
        )

    def test_forsok_pa_andre_quizer_er_ikke_ovinger(self):
        # Forsøkene på B har spørsmål i `innhold`, men røres ikke.
        okt_b = start_eller_fortsett_okt(self.quiz_b)
        self.assertEqual(okt_b.type, Okttype.FORSOK)
        far = list(Okt.objects.filter(pk=okt_b.pk).values())
        self._slett()
        self.assertEqual(list(Okt.objects.filter(pk=okt_b.pk).values()), far)


class GenereringTest(SlettQuizTestCase):
    def test_aktiv_jobb_for_notatet_rores_ikke(self):
        jobb = self._jobb(status=Jobbstatus.LAGER)
        far = list(Genereringsjobb.objects.filter(pk=jobb.pk).values())
        self._slett()
        self.assertEqual(list(Genereringsjobb.objects.filter(pk=jobb.pk).values()), far)

    def test_gammel_s8_fane_for_quizen_sendes_til_s7(self):
        jobb = self.quiz.jobb
        self._slett()
        svar = self._steg(jobb)
        self.assertEqual(svar.status_code, 200)
        self.assertEqual(svar["HX-Redirect"], self.notat_url)
        self.assertFalse(Okt.objects.filter(quiz__jobb=jobb).exists())
        # S7 sier hvorfor fanen havnet der.
        html = self.client.get(self.notat_url).content.decode()
        self.assertIn("Quizen er slettet.", MELDING.findall(html))
        # S8 for den ferdige jobben går også til notatet.
        self.assertRedirects(self.client.get(f"/jobber/{jobb.pk}/"), self.notat_url)


class TilgangTest(SlettQuizTestCase):
    def test_andres_quiz_gir_404_ved_get_og_post(self):
        annen = _innlogget(lag_bruker("annen@eks.no"))
        emne = Emne.objects.create(eier=annen, navn="Hemmelig emne")
        notat = last_opp(emne, SimpleUploadedFile("hemmelig.txt", b"Hemmelig."), annen)
        quiz = self._quiz(notat)
        far = _alt_om(quiz.pk)
        url = f"/quizer/{quiz.pk}/slett/"
        svar = self.client.get(url)
        self.assertEqual(svar.status_code, 404)
        self.assertNotContains(svar, "hemmelig", status_code=404)
        with self.captureOnCommitCallbacks(execute=True):
            svar = self.client.post(url)
        self.assertEqual(svar.status_code, 404)
        self.assertEqual(_alt_om(quiz.pk), far)

    def test_andre_metoder_avvises(self):
        for metode in (self.client.put, self.client.delete):
            with self.subTest(metode=metode.__name__):
                self.assertEqual(metode(self.url).status_code, 405)
        self.assertTrue(Quiz.objects.filter(pk=self.quiz.pk).exists())

    def test_utlogget_sendes_til_innlogging(self):
        self.client.logout()
        for metode in (self.client.get, self.client.post):
            with self.subTest(metode=metode.__name__):
                svar = metode(self.url)
                self.assertEqual(svar.status_code, 302)
                self.assertIn("/logg-inn/", svar["Location"])
        self.assertTrue(Quiz.objects.filter(pk=self.quiz.pk).exists())


class ZipTest(MedFilerTestCase):
    def test_zip_sidene_virker_etter_at_quizen_er_slettet(self):
        godta(self.bruker)
        kjede = lag_kjede(self.bruker, zip=True)
        # En quiz finnes bare etter en ferdig jobb. Med en fil hoppet over blir S8b stående.
        Genereringsjobb.objects.filter(pk=kjede[Genereringsjobb].pk).update(
            status=Jobbstatus.FERDIG
        )
        opplasting = kjede[Zipopplasting]
        Zipopplasting.objects.filter(pk=opplasting.pk).update(
            overhoppet=[{"navn": "video.mp4", "grunn": "formatet støttes ikke"}]
        )
        with self.captureOnCommitCallbacks(execute=True):
            svar = self.client.post(f"/quizer/{kjede[Quiz].pk}/slett/")
        self.assertRedirects(
            svar, f"/notater/{kjede[Notat].pk}/", fetch_redirect_response=False
        )
        self.assertFalse(Quiz.objects.filter(pk=kjede[Quiz].pk).exists())
        svar = self.client.get(f"/zip/{opplasting.pk}/")
        self.assertEqual(svar.status_code, 200)
        self.assertContains(svar, "forelesning")
        svar = self.client.post(f"/zip/{opplasting.pk}/steg/", {"vist": ""})
        self.assertEqual(svar.status_code, 200)
