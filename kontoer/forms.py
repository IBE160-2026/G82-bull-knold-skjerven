"""Skjemaer for registrering, innlogging, nytt passord og sletting av konto (FR-1, FR-2, FR-37, FR-38)."""

from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.core.exceptions import ValidationError

from farequiz import feilmeldinger


def _norske_passordfeil(feil):
    """Feilene fra passordreglene, med vår tekst for et for kort passord (FR-1)."""
    return ValidationError(
        [
            ValidationError(feilmeldinger.FOR_KORT_PASSORD, code=e.code)
            if e.code == "password_too_short"
            else e
            for e in feil.error_list
        ]
    )


class RegistrerForm(forms.Form):
    """E-post og passord. En brukt e-post gir feil uansett store og små bokstaver."""

    email = forms.EmailField(
        label="E-post",
        max_length=254,
        error_messages={
            "required": feilmeldinger.UGYLDIG_EPOST,
            "invalid": feilmeldinger.UGYLDIG_EPOST,
            "max_length": feilmeldinger.UGYLDIG_EPOST,
        },
    )
    passord = forms.CharField(
        label="Passord",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": feilmeldinger.FOR_KORT_PASSORD},
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise ValidationError(feilmeldinger.EPOST_FINNES, code="epost_finnes")
        return email

    def clean_passord(self):
        passord = self.cleaned_data["passord"]
        try:
            password_validation.validate_password(passord)
        except ValidationError as feil:
            raise _norske_passordfeil(feil) from None
        return passord

    def lagre(self):
        """Lager brukeren. Passordet lagres bare som hash."""
        return get_user_model().objects.create_user(
            self.cleaned_data["email"], self.cleaned_data["passord"]
        )


class LoggInnForm(AuthenticationForm):
    """Innlogging med e-post. Alle feil gir samme melding."""

    username = forms.CharField(
        label="E-post",
        widget=forms.EmailInput,
        error_messages={
            "required": feilmeldinger.FEIL_INNLOGGING,
            "max_length": feilmeldinger.FEIL_INNLOGGING,
        },
    )
    password = forms.CharField(
        label="Passord",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": feilmeldinger.FEIL_INNLOGGING},
    )

    error_messages = {
        "invalid_login": feilmeldinger.FEIL_INNLOGGING,
        "inactive": feilmeldinger.FEIL_INNLOGGING,
    }

    @property
    def feilmelding(self):
        """Meldingen som vises over skjemaet. Den er lik for alle feil."""
        return feilmeldinger.FEIL_INNLOGGING if self.errors else ""


class EndrePassordForm(PasswordChangeForm):
    """Nytt passord på S17 (FR-37). Djangos `PasswordChangeForm` med norske tekster.

    Feilen for ulike passord står ved det andre feltet, og feilen fra
    passordreglene ved det første, der passordet skrives. Et nytt passord som er
    likt det nåværende, avvises.
    """

    error_messages = {
        "password_mismatch": feilmeldinger.PASSORDENE_ULIKE,
        "password_incorrect": feilmeldinger.FEIL_NAVAERENDE_PASSORD,
    }
    old_password = forms.CharField(
        label="Nåværende passord",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": feilmeldinger.SKRIV_PASSORDET},
    )
    new_password1 = forms.CharField(
        label="Nytt passord",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": feilmeldinger.SKRIV_NYTT_PASSORD},
    )
    new_password2 = forms.CharField(
        label="Gjenta nytt passord",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": feilmeldinger.GJENTA_PASSORDET},
    )

    def clean(self):
        self.validate_passwords("new_password1", "new_password2")
        passord = self.cleaned_data.get("new_password1")
        if passord:
            try:
                password_validation.validate_password(passord, self.user)
            except ValidationError as feil:
                self.add_error("new_password1", _norske_passordfeil(feil))
            else:
                if self.user.check_password(passord):
                    self.add_error(
                        "new_password1",
                        ValidationError(
                            feilmeldinger.SAMME_PASSORD, code="samme_passord"
                        ),
                    )
        return self.cleaned_data


class SlettKontoForm(forms.Form):
    """Passordet som bekrefter slettingen på S18 (FR-38)."""

    passord = forms.CharField(
        label="Passord",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": feilmeldinger.SLETT_SKRIV_PASSORDET},
    )

    def __init__(self, bruker, *args, **kwargs):
        self.bruker = bruker
        super().__init__(*args, **kwargs)

    def clean_passord(self):
        passord = self.cleaned_data["passord"]
        if not self.bruker.check_password(passord):
            raise ValidationError(feilmeldinger.SLETT_FEIL_PASSORD, code="feil_passord")
        return passord
