"""Oversikt (S3): emnene og boksen «Fortsett der du slapp»."""

from django.db.models import Count, Prefetch
from django.db.models.functions import Lower
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from studier.models import Emne, Okt, Oktstatus, Okttype, Svar
from studier.services import dekningsgrad
from studier.services.okter import forste_ubesvarte_i, fremdrift_tekst
from studier.tilgang import egne


def _fortsett_rader(bruker):
    """Påbegynte forsøk og øvingsøkter, nyeste først, for «Fortsett der du slapp» (FR-18).

    Svarene hentes med én ekstra spørring uansett antall rader.
    """
    okter = (
        egne(Okt, bruker)
        .filter(status=Oktstatus.PABEGYNT)
        .select_related("quiz", "notat", "emne")
        .prefetch_related(
            Prefetch("svar", queryset=Svar.objects.only("okt_id", "sporsmal_id"))
        )
        .order_by("-sist_endret", "-pk")
    )
    rader = []
    for okt in okter:
        svart = {svar.sporsmal_id for svar in okt.svar.all()}
        # Samme regel som `forste_ubesvarte`, men uten en spørring per økt. Er alle
        # besvart, går lenken til Se over og lever (D4, AD-16).
        forste = forste_ubesvarte_i(okt.innhold, svart)
        oving = okt.type == Okttype.OVING
        tittel = (
            f"Øv på feil, {len(okt.innhold)} spørsmål"
            if oving
            else f"{okt.quiz.get_vanskelighetsgrad_display()}, {len(okt.innhold)} spørsmål"
        )
        rader.append(
            {
                "okt": okt,
                "tittel_id": f"fortsett-{okt.pk}",
                "fremdrift_id": f"fortsett-fremdrift-{okt.pk}",
                "tittel": tittel,
                "lenketekst": "Fortsett øvingen" if oving else "Fortsett quizen",
                "emne": okt.emne.navn,
                # Øving for et helt emne har ikke notat (story 7.2).
                "notat": okt.notat.navn if okt.notat_id is not None else "alle notater",
                "fremdrift": fremdrift_tekst(okt.innhold, svart),
                "url": reverse("studier:lever", args=[okt.pk])
                if forste is None
                else reverse("studier:sporsmal", args=[okt.pk, forste]),
            }
        )
    return rader


@require_http_methods(["GET", "HEAD"])
def startside(request):
    """Oversikt (S3): emnene til innlogget bruker, alfabetisk, med dekningsgrad, og under dem «Fortsett der du slapp»."""
    emner = list(
        egne(Emne, request.user)
        .annotate(antall_notater=Count("notater"))
        .order_by(Lower("navn"), "pk")
    )
    # Dekningsgraden for alle emnene i et fast antall spørringer (FR-25).
    dekninger = dekningsgrad.for_emner(emner)
    for emne in emner:
        emne.dekning = dekninger[emne.pk]
    return render(
        request,
        "studier/oversikt.html",
        {
            "emner": emner,
            "fortsett_rader": _fortsett_rader(request.user),
            "brodsmuler_oversikt": [{"tekst": "Oversikt"}],
        },
    )
