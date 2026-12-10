"""Innlogging, registrering, utlogging, vilkår, personvernerklæring og kontosiden (FR-1, FR-2, FR-7, FR-37, FR-38)."""

from urllib.parse import urlsplit

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.views import LoginView, LogoutView, RedirectURLMixin
from django.db import IntegrityError
from django.shortcuts import redirect, render, resolve_url
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.views.generic import TemplateView

from farequiz import feilmeldinger
from kontoer import testbruker
from kontoer.forms import EndrePassordForm, LoggInnForm, RegistrerForm, SlettKontoForm
from studier.services.sletting import slett_bruker
from studier.services.vilkar import godta_vilkar


def _er_utlogging(neste):
    """Sann når `neste` peker på utloggingen, som bare tar imot POST."""
    sti = urlsplit(neste).path.rstrip("/")
    return sti == reverse("kontoer:logg_ut").rstrip("/")


class UtenUtloggingSomMalMixin:
    """Følger ikke `next` til utloggingen, fordi en GET dit gir 405."""

    def get_redirect_url(self):
        neste = super().get_redirect_url()
        return "" if neste and _er_utlogging(neste) else neste


class LoggInnView(UtenUtloggingSomMalMixin, LoginView):
    """S1: hero, informasjonskort og innloggingsskjemaet."""

    template_name = "kontoer/logg_inn.html"
    authentication_form = LoggInnForm
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        kontekst = super().get_context_data(**kwargs)
        neste = kontekst[self.redirect_field_name]
        if neste and neste != "/":
            kontekst["okt_utlopt"] = feilmeldinger.OKT_UTLOPT
        # Malen viser dem bare i testmodus (FR-28).
        kontekst["testbruker_epost"] = testbruker.EPOST
        kontekst["testbruker_passord"] = testbruker.PASSORD
        return kontekst


class LoggUtView(LogoutView):
    """Bare POST. Sender til innlogging (LOGOUT_REDIRECT_URL)."""


@login_not_required
@require_http_methods(["GET", "POST"])
def registrer(request):
    """S2. En ny konto logges inn og sendes til startsiden."""
    if request.user.is_authenticated:
        return redirect(resolve_url(settings.LOGIN_REDIRECT_URL))
    form = RegistrerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            bruker = form.lagre()
        except IntegrityError:
            # To registreringer med samme e-post samtidig.
            form.add_error("email", feilmeldinger.EPOST_FINNES)
        else:
            login(request, bruker)
            return redirect(resolve_url(settings.LOGIN_REDIRECT_URL))
    return render(request, "kontoer/registrer.html", {"form": form})


class VilkarView(UtenUtloggingSomMalMixin, RedirectURLMixin, TemplateView):
    """S1b. Vises til vilkårene er godtatt. Uten JavaScript er den en vanlig side."""

    template_name = "kontoer/vilkar.html"
    next_page = "/"
    http_method_names = ["get", "post", "head", "options"]

    def get(self, request, *args, **kwargs):
        if request.user.vilkar_godtatt is not None:
            return redirect(self.get_success_url())
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        godta_vilkar(request.user)
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        kontekst = super().get_context_data(**kwargs)
        kontekst[self.redirect_field_name] = self.get_redirect_url()
        return kontekst


@login_not_required
@require_http_methods(["GET", "HEAD"])
def brukervilkar(request):
    """Brukervilkårene. Offentlig side, slik personvernerklæringen er."""
    return render(request, "kontoer/brukervilkar.html")


@login_not_required
@require_http_methods(["GET", "HEAD"])
def personvern(request):
    """S15. Offentlig side."""
    return render(request, "kontoer/personvern.html")


def _er_testbruker(bruker):
    """Testbrukeren fra S1 deles av alle som tester appen. Den kan ikke endres eller slettes."""
    return bruker.email == testbruker.EPOST


def _avvis_testbruker(request):
    messages.error(request, feilmeldinger.TESTBRUKER_LAST)
    return redirect("kontoer:konto")


def _konto_side(request, form, status=200):
    return render(
        request,
        "kontoer/konto.html",
        {
            "form": form,
            "er_testbruker": _er_testbruker(request.user),
            "brodsmuler": [
                {"tekst": "Oversikt", "url": reverse("startside")},
                {"tekst": "Konto"},
            ],
            "tilbake_url": reverse("startside"),
            "tilbake_tekst": "Tilbake til Oversikt",
        },
        status=status,
    )


@require_http_methods(["GET", "HEAD"])
def konto(request):
    """S17: e-posten, «Endre passord» og inngangen til «Slett konto»."""
    return _konto_side(request, EndrePassordForm(request.user))


@require_http_methods(["GET", "HEAD", "POST"])
def endre_passord(request):
    """POST endrer passordet (FR-37). Brukeren blir innlogget etter at passordet er byttet.

    En feil vises på S17 under denne adressen. GET (for eksempel en ny innlasting
    etter en feil) sender til `/konto/`.
    """
    if request.method != "POST":
        return redirect("kontoer:konto")
    if _er_testbruker(request.user):
        return _avvis_testbruker(request)
    form = EndrePassordForm(request.user, request.POST)
    if not form.is_valid():
        return _konto_side(request, form)
    bruker = form.save()
    update_session_auth_hash(request, bruker)
    messages.success(request, feilmeldinger.PASSORD_ENDRET)
    return redirect("kontoer:konto")


@require_http_methods(["GET", "HEAD", "POST"])
def slett_konto(request):
    """S18 (FR-38). GET viser bekreftelsen, POST med riktig passord sletter kontoen."""
    bruker = request.user
    if _er_testbruker(bruker):
        return _avvis_testbruker(request)
    form = SlettKontoForm(bruker, request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        slett_bruker(bruker)
        logout(request)
        # Meldingen legges til etter utloggingen, som tømmer sesjonen.
        messages.success(request, feilmeldinger.KONTO_SLETTET)
        return redirect("kontoer:logg_inn")
    konto_url = reverse("kontoer:konto")
    return render(
        request,
        "kontoer/slett_konto.html",
        {
            "form": form,
            "brodsmuler": [
                {"tekst": "Oversikt", "url": reverse("startside")},
                {"tekst": "Konto", "url": konto_url},
                {"tekst": "Slett konto"},
            ],
            "tilbake_url": konto_url,
            "tilbake_tekst": "Tilbake til Konto",
        },
    )
