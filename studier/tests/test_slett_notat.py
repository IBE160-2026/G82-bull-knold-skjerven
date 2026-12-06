"""Tester for å slette et notat (FR-10, AD-14, AD-16), én per rad i I/O-matrisen i spec-slette-notat."""

import re
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from django.utils import timezone

from farequiz import feilmeldinger
from studier.models import (
    Alternativ,
    Emne,
    Feilbankrad,
    Genereringsjobb,
    Jobbstatus,
    Notat,
    Okt,
    Oktstatus,
    Quiz,
    Sporsmal,
    Svar,
)
from studier.services import dekningsgrad
from studier.services.notater import last_opp
from studier.services.okter import lagre_svar, lever_okt, start_eller_fortsett_okt
from studier.services.sletting import slett_notat
from studier.tests.fabrikk import lag_bruker
from studier.tests.test_generering import _quiz_json, _raatt
from studier.tests.test_okter import OktTestCase
from studier.tests.test_slett_emne import _innlogget


def _rader_i(notat_pk):
    """Antall rader per modell som hører til notatet med denne pk-en."""
    return {
        Notat: Notat.objects.filter(pk=notat_pk).count(),
        Genereringsjobb: Genereringsjobb.objects.filter(notat_id=notat_pk).count(),
        Quiz: Quiz.objects.filter(notat_id=notat_pk).count(),
        Sporsmal: Sporsmal.objects.filter(quiz__notat_id=notat_pk).count(),
        Alternativ: Alternativ.objects.filter(
            sporsmal__quiz__notat_id=notat_pk
        ).count(),
        Okt: Okt.objects.filter(notat_id=notat_pk).count(),
        Svar: Svar.objects.filter(sporsmal__quiz__notat_id=notat_pk).count(),
        Feilbankrad: Feilbankrad.objects.filter(
            sporsmal__quiz__notat_id=notat_pk
        ).count(),
    }


def _alt_om(notat_pk):
    """Alle radene som hører til notatet, med verdiene. Viser om noe er endret."""
    return {
        "notat": list(Notat.objects.filter(pk=notat_pk).values()),
        "quizer": list(Quiz.objects.filter(notat_id=notat_pk).order_by("pk").values()),
        "okter": list(Okt.objects.filter(notat_id=notat_pk).order_by("pk").values()),
        "svar": list(
            Svar.objects.filter(sporsmal__quiz__notat_id=notat_pk)
            .order_by("pk")
            .values()
        ),
        "feilbank": list(
            Feilbankrad.objects.filter(sporsmal__quiz__notat_id=notat_pk)
            .order_by("pk")
            .values()
        ),
    }


class SlettNotatTestCase(OktTestCase):
    """Notat A (`self.notat`, 5 spørsmål) og notat B (5 spørsmål) i samme emne."""

    def setUp(self):
        super().setUp()
        self.notat_b = last_opp(
            self.emne, SimpleUploadedFile("b.txt", b"Notat B."), self.bruker
        )
        self.quiz_b = self._quiz(
            self.notat_b,
            antall=5,
            raatt=_raatt(5, _quiz_json(5).replace("Spørsmål", "B-spørsmål")),
        )
        self.a = list(self.quiz.sporsmal.order_by("id"))
        self.b = list(self.quiz_b.sporsmal.order_by("id"))
        self.url = f"/notater/{self.notat.pk}/slett/"
        self.fil = self.media / self.notat.fil.name
        self.fil_b = self.media / self.notat_b.fil.name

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

    def _slett(self):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(self.url)


class VisSlettesidenTest(SlettNotatTestCase):
    def test_s13b_viser_navn_antall_og_knapper_i_riktig_rekkefolge(self):
        svar = self.client.get(self.url)
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn("Slette notatet «notat»?", html)
        self.assertIn(
            "Dette sletter notatet med fila, 1 quiz, forsøkene, feilbanken og all "
            "historikk for notatet. Spørsmålene fra notatet fjernes også fra "
            "«Øv på feil» for hele emnet. Andre notater i emnet påvirkes ikke. "
            "Det kan ikke angres.",
            html,
        )
        self.assertEqual(html.count("<h1"), 1)
        self.assertNotIn("<dialog", html)
        avbryt = html.index(">Avbryt</a>")
        skjema = html.index(f'<form method="post" action="{self.url}"')
        fareknapp = html.index("Slett notatet og alt innhold")
        self.assertLess(avbryt, skjema)
        self.assertLess(skjema, fareknapp)
        self.assertIn("bg-error", html[skjema:fareknapp])
        self.assertIn("csrfmiddlewaretoken", html[skjema:fareknapp])
        avbryt_lenke = html[html.rindex("<a ", 0, avbryt) : avbryt]
        self.assertIn(f'href="/notater/{self.notat.pk}/"', avbryt_lenke)
        self.assertIsNone(re.search(r'tabindex="[1-9]', html))
        self.assertIn("<title>Slett notat – notat – FåreQuiz</title>", html)

    def test_flertall_i_teksten(self):
        self._quiz(self.notat, antall=5)
        html = self.client.get(self.url).content.decode()
        self.assertIn("Dette sletter notatet med fila, 2 quizer, forsøkene,", html)

    def test_notat_uten_quiz_har_egen_tekst(self):
        uten = last_opp(self.emne, SimpleUploadedFile("c.txt", b"C."), self.bruker)
        html = self.client.get(f"/notater/{uten.pk}/slett/").content.decode()
        self.assertIn(
            "Dette sletter notatet med fila. Det har ingen quizer ennå. "
            "Det kan ikke angres.",
            html,
        )

    def test_brodsmuler_og_tilbake_til_notatet(self):
        html = self.client.get(self.url).content.decode()
        self.assertIn('aria-label="Tilbake til notat"', html)
        self.assertIn(
            f'<a href="/emner/{self.emne.pk}/" class="underline">Webutvikling</a>', html
        )
        self.assertIn(
            f'<a href="/notater/{self.notat.pk}/" class="underline">notat</a>', html
        )
        self.assertIn('<span aria-current="page">Slett notat</span>', html)

    def test_s7_har_slett_notat_over_endre_notatnavn(self):
        html = self.client.get(self.notat_url).content.decode()
        lenke = html.index(f'href="{self.url}"')
        self.assertIn(">Slett notat</a>", html)
        self.assertIn("border-error", html[lenke : html.index(">Slett notat</a>")])
        self.assertLess(
            html.index('id="historikk-overskrift"'), html.index(">Slett notat</a>")
        )
        self.assertLess(
            html.index(">Slett notat</a>"), html.index(">Endre notatnavn</summary>")
        )

    def test_get_sletter_ingenting(self):
        self._lever_forsok(self.quiz)
        far = _alt_om(self.notat.pk)
        with self.captureOnCommitCallbacks(execute=True) as tilbakekall:
            self.client.get(self.url)
        self.assertEqual(tilbakekall, [])
        self.assertEqual(_alt_om(self.notat.pk), far)
        self.assertTrue(self.fil.exists())


class SlettTest(SlettNotatTestCase):
    def test_post_sletter_alt_og_fila_etter_commit_og_sender_til_s4(self):
        self._lever_forsok(self.quiz, riktig=False)
        start_eller_fortsett_okt(notat=self.notat)
        self.assertTrue(Feilbankrad.objects.filter(sporsmal__in=self.a).exists())
        self.assertTrue(self.fil.exists())
        with self.captureOnCommitCallbacks(execute=False) as tilbakekall:
            svar = self.client.post(self.url)
        self.assertRedirects(svar, f"/emner/{self.emne.pk}/")
        self.assertEqual(set(_rader_i(self.notat.pk).values()), {0})
        # Fila står til transaksjonen er committet.
        self.assertEqual(len(tilbakekall), 1)
        self.assertTrue(self.fil.exists())
        tilbakekall[0]()
        self.assertFalse(self.fil.exists())
        self.assertTrue(self.fil_b.exists())

    def test_notatet_er_borte_fra_s4_s3_og_dekningsgraden(self):
        self._lever_forsok(self.quiz, riktig=True)
        self._lever_forsok(self.quiz_b, riktig=False)
        Notat.objects.filter(pk=self.notat.pk).update(navn="Slettes")
        dekning_b = dekningsgrad.for_notat(self.notat_b)
        self._slett()
        # Første visning har statusmeldingen med navnet (spec-bekreftelse-etter-sletting).
        emneside = self.client.get(f"/emner/{self.emne.pk}/").content.decode()
        self.assertIn("Notatet «Slettes» er slettet.", emneside)
        emneside = self.client.get(f"/emner/{self.emne.pk}/").content.decode()
        self.assertNotIn("Slettes", emneside)
        self.assertNotIn(f"/notater/{self.notat.pk}/", emneside)
        self.assertNotIn("Slettes", self.client.get("/").content.decode())
        self.assertEqual(
            dekningsgrad.for_emner([self.emne])[self.emne.pk], dekning_b.total
        )

    def test_tilbakerulling_beholder_rader_og_fil(self):
        self._lever_forsok(self.quiz)
        far = _alt_om(self.notat.pk)

        class Avbrutt(Exception):
            pass

        with self.captureOnCommitCallbacks(execute=True) as tilbakekall:
            try:
                with transaction.atomic():
                    slett_notat(self.notat)
                    raise Avbrutt
            except Avbrutt:
                pass
        self.assertEqual(tilbakekall, [])
        self.assertEqual(_alt_om(self.notat.pk), far)
        self.assertTrue(self.fil.exists())

    def test_fil_som_mangler_gir_ingen_feil(self):
        self.fil.unlink()
        with self.assertNoLogs("studier.services.sletting", level="WARNING"):
            svar = self._slett()
        self.assertRedirects(svar, f"/emner/{self.emne.pk}/")
        self.assertFalse(Notat.objects.filter(pk=self.notat.pk).exists())

    def test_allerede_slettet_gir_404(self):
        self._slett()
        self.assertEqual(self.client.post(self.url).status_code, 404)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_tjenesten_gjor_ingenting_for_et_slettet_notat(self):
        slett_notat(self.notat)
        slett_notat(self.notat)
        self.assertFalse(Notat.objects.filter(pk=self.notat.pk).exists())


class AndreNotaterTest(SlettNotatTestCase):
    def test_b_er_uendret(self):
        self._lever_forsok(self.quiz, riktig=False)
        self._lever_forsok(self.quiz_b, riktig=False)
        okt_b = self._lever_forsok(self.quiz_b, riktig=True)
        start_eller_fortsett_okt(notat=self.notat_b)
        far = _alt_om(self.notat_b.pk)
        dekning_far = dekningsgrad.for_notat(self.notat_b)
        self._slett()
        self.assertEqual(_alt_om(self.notat_b.pk), far)
        self.assertEqual(dekningsgrad.for_notat(self.notat_b), dekning_far)
        self.assertTrue(self.fil_b.exists())
        self.assertEqual(
            self.client.get(f"/okter/{okt_b.pk}/resultat/").status_code, 200
        )
        self.assertEqual(self.client.get(self.notat_b_url).status_code, 200)

    @property
    def notat_b_url(self):
        return f"/notater/{self.notat_b.pk}/"


class EmneovingTest(SlettNotatTestCase):
    def _emneoving(self):
        okt = start_eller_fortsett_okt(emne=self.emne)
        self.assertIsNotNone(okt)
        self.assertIsNone(okt.notat_id)
        return okt

    def test_pabegynt_emneoving_beholder_bare_b_og_kan_leveres(self):
        self._apne(self.b[0], self.a[0], self.b[1], self.a[1])
        okt = self._emneoving()
        self.assertEqual(len(okt.innhold), 4)
        rad_b0, rad_b1 = okt.innhold[0], okt.innhold[2]
        # Svar på B[0] og A[0] før slettingen.
        self.assertEqual(okt.innhold[1]["sporsmal"], self.a[0].pk)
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
        svar = self.client.post(f"/emner/{self.emne.pk}/ov/")
        self.assertRedirects(svar, f"/okter/{okt.pk}/sporsmal/2/")
        self.assertEqual(
            self.client.get(f"/okter/{okt.pk}/sporsmal/2/").status_code, 200
        )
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

    def test_levert_emneoving_viser_bare_b_med_ny_poengsum(self):
        self._apne(self.b[0], self.a[0], self.a[1], self.b[1])
        okt = self._emneoving()
        riktige = {self.b[0].pk, self.a[0].pk, self.a[1].pk}
        for rad in okt.innhold:
            s = Sporsmal.objects.get(pk=rad["sporsmal"])
            alternativ = s.alternativer.filter(er_riktig=s.pk in riktige).first()
            lagre_svar(okt, s, alternativ)
        lever_okt(okt)
        okt.refresh_from_db()
        self.assertEqual((okt.poengsum, okt.antall), (3, 4))
        dekning_b = dekningsgrad.for_notat(self.notat_b)
        self._slett()
        okt.refresh_from_db()
        self.assertEqual(okt.status, Oktstatus.LEVERT)
        self.assertEqual(
            [rad["sporsmal"] for rad in okt.innhold], [self.b[0].pk, self.b[1].pk]
        )
        self.assertEqual((okt.poengsum, okt.antall), (1, 2))
        # Det riktige svaret på B[0] står, så dekningsgraden til B er uendret (FR-10).
        self.assertEqual(dekningsgrad.for_notat(self.notat_b), dekning_b)
        svar = self.client.get(f"/okter/{okt.pk}/resultat/")
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertIn("B-spørsmål 1?", html)
        self.assertIn("B-spørsmål 2?", html)
        self.assertNotIn(">Spørsmål 1?", html)
        self.assertNotIn(">Spørsmål 2?", html)
        self.assertIn("1 av 2", html)

    def test_pabegynt_emneoving_med_bare_a_slettes(self):
        self._apne(self.a[0], self.a[1])
        okt = self._emneoving()
        self._slett()
        self.assertFalse(Okt.objects.filter(pk=okt.pk).exists())

    def test_levert_emneoving_med_bare_a_slettes(self):
        self._apne(self.a[0])
        okt = self._emneoving()
        self._svar_alle(okt, riktig=False)
        lever_okt(okt)
        self._slett()
        self.assertFalse(Okt.objects.filter(pk=okt.pk).exists())

    def test_emneoving_uten_a_er_uendret(self):
        self._apne(self.b[0])
        okt = self._emneoving()
        self._svar_alle(okt)
        lever_okt(okt)
        far = list(Okt.objects.filter(pk=okt.pk).values())
        self._slett()
        self.assertEqual(list(Okt.objects.filter(pk=okt.pk).values()), far)

    def test_emneoving_i_et_annet_emne_er_uendret(self):
        annet = Emne.objects.create(eier=self.bruker, navn="Annet")
        notat_c = last_opp(annet, SimpleUploadedFile("c.txt", b"C."), self.bruker)
        quiz_c = self._quiz(notat_c, antall=5)
        self._apne(*quiz_c.sporsmal.all())
        okt = start_eller_fortsett_okt(emne=annet)
        far = list(Okt.objects.filter(pk=okt.pk).values())
        self._slett()
        self.assertEqual(list(Okt.objects.filter(pk=okt.pk).values()), far)


class AktivGenereringTest(SlettNotatTestCase):
    def test_jobben_slettes_og_s8_gir_sluttfragmentet(self):
        jobb = self._jobb(status=Jobbstatus.LAGER)
        self._slett()
        self.assertFalse(Genereringsjobb.objects.filter(pk=jobb.pk).exists())
        svar = self._steg(jobb)
        self.assertEqual(svar.status_code, 200)
        self.assertContains(svar, feilmeldinger.NOTAT_FINNES_IKKE)


class TilgangTest(SlettNotatTestCase):
    def test_andres_notat_gir_404_ved_get_og_post(self):
        annen = _innlogget(lag_bruker("annen@eks.no"))
        emne = Emne.objects.create(eier=annen, navn="Hemmelig emne")
        notat = last_opp(emne, SimpleUploadedFile("hemmelig.txt", b"Hemmelig."), annen)
        self._quiz(notat)
        fil = self.media / notat.fil.name
        far = _alt_om(notat.pk)
        url = f"/notater/{notat.pk}/slett/"
        svar = self.client.get(url)
        self.assertEqual(svar.status_code, 404)
        self.assertNotContains(svar, "hemmelig", status_code=404)
        with self.captureOnCommitCallbacks(execute=True):
            svar = self.client.post(url)
        self.assertEqual(svar.status_code, 404)
        self.assertEqual(_alt_om(notat.pk), far)
        self.assertTrue(fil.exists())

    def test_utlogget_sendes_til_innlogging(self):
        self.client.logout()
        for metode in (self.client.get, self.client.post):
            with self.subTest(metode=metode.__name__):
                svar = metode(self.url)
                self.assertEqual(svar.status_code, 302)
                self.assertIn("/logg-inn/", svar["Location"])
        self.assertTrue(Notat.objects.filter(pk=self.notat.pk).exists())
