"""Views for emner og notater: Nytt emne (S16), emnesiden (S4), Slett emne (S13), Slett notat (S13b), Slett quiz (S13c),
Last opp notat (S5/S6), quizer fra en ZIP (S8b), notatsiden (S7) med sammendraget, generering (S8),
Ta quiz (S9), Se over og lever (S10), Resultat (S11) og Meld som feil. Oversikt (S3) ligger i farequiz/views.py."""

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Count, Exists, OuterRef, Prefetch, Q
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.template.defaultfilters import date as datofilter
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

import ki
from farequiz import feilmeldinger
from studier.forms import EmneForm, NotatForm, NotatNavnForm, NyQuizForm
from studier.models import (
    Alternativ,
    Emne,
    Feilbankrad,
    Feilkode,
    Genereringsjobb,
    Hendelse,
    Jobbstatus,
    Notat,
    Okt,
    Oktstatus,
    Okttype,
    Quiz,
    Sammendrag,
    Sammendragstatus,
    Sporsmal,
    Svar,
    Vanskelighetsgrad,
    Zipopplasting,
)
from studier.services import dekningsgrad
from studier.services.emner import gi_nytt_navn, opprett_emne
from studier.services.emner import slett_emne as slett_emne_tjeneste
from studier.services.feilbank import (
    RIKTIGE_FOR_LAERT,
    antall_apne_per_notat,
    apne_rader,
    fasit_synlig,
)
from studier.services.generering import (
    SLUTTSTATUSER,
    aktiv_jobb,
    kjor_steg,
    opprett_jobb,
)
from studier.services.notater import MAKS_STORRELSE
from studier.services.notater import gi_nytt_navn as gi_notat_nytt_navn
from studier.services.notater import last_opp as last_opp_tjeneste
from studier.services.okter import (
    OktErLevert,
    SvarAvvist,
    UbesvarteSporsmal,
    besvarte,
    element,
    forste_ubesvarte,
    fremdrift_tekst,
    lagre_svar,
    lever_okt,
    okt_omfang,
    omfang_filter,
    start_eller_fortsett_okt,
)
from studier.services.sammendrag import for_notater as sammendrag_for_notater
from studier.services.sammendrag import kjor_sammendrag, prov_igjen, utlop
from studier.services.sletting import slett_notat as slett_notat_tjeneste
from studier.services.sletting import slett_quiz as slett_quiz_tjeneste
from studier.services.sporsmal import meld_sporsmal
from studier.services.zip import MAKS_ZIP, last_opp_zip
from studier.tilgang import egne, hent_egen, hent_egen_eller_none, hent_egen_uten_404

# Så mange quizer vises på notatsiden før resten legges bak «Vis eldre quizer» (F5).
QUIZER_SYNLIGE = 3


def _oversikt_brodsmule():
    return [{"tekst": "Oversikt", "url": reverse("startside")}]


@require_http_methods(["GET", "HEAD", "POST"])
def ny_emne(request):
    form = EmneForm(
        request.POST if request.method == "POST" else None, eier=request.user
    )
    if request.method == "POST" and form.is_valid():
        try:
            emne = opprett_emne(request.user, form.cleaned_data["navn"])
        except IntegrityError:
            form.add_error("navn", feilmeldinger.NAVN_TATT)
        else:
            return redirect("studier:emne", pk=emne.pk)
    return render(
        request,
        "studier/ny_emne.html",
        {
            "form": form,
            "tilbake_url": reverse("startside"),
            "tilbake_tekst": "Tilbake til Oversikt",
            "brodsmuler": [*_oversikt_brodsmule(), {"tekst": "Nytt emne"}],
        },
    )


def _vis_emne(request, objekt, form):
    """S4. Dekningsgraden og feilbanken for emnet og hvert notat, i et fast antall spørringer (FR-25)."""
    notater = list(objekt.notater.order_by("-opprettet", "-pk"))
    dekninger = dekningsgrad.for_notater(notater)
    i_feilbanken = antall_apne_per_notat(notater)
    for notat in notater:
        notat.dekning = dekninger[notat.pk]
        notat.i_feilbanken = i_feilbanken[notat.pk]
    return render(
        request,
        "studier/emne.html",
        {
            "emne": objekt,
            "notater": notater,
            "emne_dekning": dekningsgrad.snitt(dekninger.values()),
            "emne_i_feilbanken": sum(i_feilbanken.values()),
            # «Øv på feil» for hele emnet (story 7.2, D2).
            "ov": _ov_knapp(objekt, request.user),
            "navn_form": form,
            "tilbake_url": reverse("startside"),
            "tilbake_tekst": "Tilbake til Oversikt",
            "brodsmuler": [*_oversikt_brodsmule(), {"tekst": objekt.navn}],
        },
    )


@require_http_methods(["GET", "HEAD"])
def emne(request, pk):
    objekt = hent_egen(Emne, pk, request.user)
    form = EmneForm(initial={"navn": objekt.navn}, eier=request.user, emne=objekt)
    return _vis_emne(request, objekt, form)


@require_http_methods(["POST"])
def endre_navn(request, pk):
    objekt = hent_egen(Emne, pk, request.user)
    form = EmneForm(request.POST, eier=request.user, emne=objekt)
    if form.is_valid():
        try:
            gi_nytt_navn(objekt, form.cleaned_data["navn"])
        except IntegrityError:
            objekt.refresh_from_db(fields=["navn"])
            form.add_error("navn", feilmeldinger.NAVN_TATT)
        else:
            return redirect("studier:emne", pk=objekt.pk)
    return _vis_emne(request, objekt, form)


@require_http_methods(["GET", "HEAD", "POST"])
def slett_emne(request, pk):
    objekt = hent_egen(Emne, pk, request.user)
    if request.method == "POST":
        slett_emne_tjeneste(objekt)
        # Statusmeldingen vises én gang på S3 (partials/meldinger.html).
        messages.success(request, f"Emnet «{objekt.navn}» er slettet.")
        return redirect("startside")
    emne_url = reverse("studier:emne", args=[objekt.pk])
    return render(
        request,
        "studier/slett_emne.html",
        {
            "emne": objekt,
            "antall_notater": objekt.notater.count(),
            "antall_quizer": Quiz.objects.filter(notat__emne=objekt).count(),
            "tilbake_url": emne_url,
            "tilbake_tekst": f"Tilbake til {objekt.navn}",
            "brodsmuler": [
                *_oversikt_brodsmule(),
                {"tekst": objekt.navn, "url": emne_url},
                {"tekst": "Slett emne"},
            ],
        },
    )


def _emne_kontekst(objekt, siste, notat=None):
    """Tilbake og brødsmuler for en side under emnet: Oversikt › emne › `siste`.

    Med `notat` står notatet mellom emnet og `siste`, og Tilbake går til notatet.
    """
    emne_url = reverse("studier:emne", args=[objekt.pk])
    kontekst = {
        "emne": objekt,
        "tilbake_url": emne_url,
        "tilbake_tekst": f"Tilbake til {objekt.navn}",
        "brodsmuler": [
            *_oversikt_brodsmule(),
            {"tekst": objekt.navn, "url": emne_url},
            {"tekst": siste},
        ],
    }
    if notat is not None:
        notat_url = reverse("studier:notat", args=[notat.pk])
        kontekst["tilbake_url"] = notat_url
        kontekst["tilbake_tekst"] = f"Tilbake til {notat.navn}"
        kontekst["brodsmuler"].insert(-1, {"tekst": notat.navn, "url": notat_url})
    return kontekst


@require_http_methods(["GET", "HEAD", "POST"])
def last_opp(request, pk):
    """S5 første gang (ingen notater i noen emner), ellers S6. Virker uten JavaScript (AD-13)."""
    objekt = hent_egen(Emne, pk, request.user)
    if request.method == "POST":
        form = NotatForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data
            try:
                if form.er_zip():
                    # Én quiz per notat, laget på fremdriftssiden (FR-33).
                    opplasting = last_opp_zip(
                        objekt,
                        data["fil"],
                        request.user,
                        data["vanskelighetsgrad"],
                        data["antall"],
                    )
                    return redirect("studier:zip", pk=opplasting.pk)
                notat = last_opp_tjeneste(objekt, data["fil"], request.user)
            except ValidationError as feil:
                form.add_error("fil", feil)
            else:
                return redirect("studier:notat", pk=notat.pk)
    else:
        if request.GET.get("videre") != "1" and not egne(Notat, request.user).exists():
            return render(
                request,
                "studier/bekreft_opplasting.html",
                _emne_kontekst(objekt, "Last opp notat"),
            )
        form = NotatForm()
    return render(
        request,
        "studier/last_opp.html",
        {
            **_emne_kontekst(objekt, "Last opp notat"),
            "form": form,
            "nivaer": Vanskelighetsgrad.choices,
            "maks_storrelse": MAKS_STORRELSE,
            "maks_zip": MAKS_ZIP,
            "feil": {
                "ingen": feilmeldinger.VELG_FIL,
                "for_stor": feilmeldinger.FIL_FOR_STOR,
                "zip_for_stor": feilmeldinger.ZIP_FOR_STOR,
                "format": feilmeldinger.FIL_FEIL_FORMAT,
                "tom": feilmeldinger.FIL_TOM,
                "avbrutt": feilmeldinger.OPPLASTING_AVBRUTT,
            },
        },
    )


def _fortsett(okt):
    """Redirect til første spørsmål uten svar, eller til Se over og lever (S10) når alle er besvart (D4, AD-16)."""
    nr = forste_ubesvarte(okt)
    if nr is None:
        return redirect("studier:lever", pk=okt.pk)
    return redirect("studier:sporsmal", pk=okt.pk, nr=nr)


def _ov_knapp(omfang, bruker):
    """Tilstanden til «Øv på feil» for et notat eller et emne: antall åpne rader, påbegynt øving og URL.

    Telleren er `apne_rader(omfang)`, samme kilde som innholdet i en ny økt (AD-16).
    En påbegynt øving med et annet omfang påvirker ikke knappen.
    """
    n = apne_rader(omfang).count()
    pabegynt = (
        egne(Okt, bruker)
        .filter(type=Okttype.OVING, status=Oktstatus.PABEGYNT, **omfang_filter(omfang))
        .first()
    )
    fremdrift = (
        fremdrift_tekst(pabegynt.innhold, besvarte(pabegynt))
        if pabegynt is not None
        else ""
    )
    return {
        "n": n,
        "pabegynt": pabegynt is not None,
        "fremdrift": fremdrift,
        "last": n == 0 and pabegynt is None,
        "url": reverse(
            "studier:ov_pa_feil_emne"
            if isinstance(omfang, Emne)
            else "studier:ov_pa_feil",
            args=[omfang.pk],
        ),
    }


@require_POST
def ov_pa_feil(request, pk):
    """«Øv på feil» på S7 og S11: fortsetter notatets øving eller starter en ny (FR-22)."""
    objekt = hent_egen(Notat, pk, request.user)
    okt = start_eller_fortsett_okt(notat=objekt)
    if okt is None:
        return redirect("studier:notat", pk=objekt.pk)
    return _fortsett(okt)


@require_POST
def ov_pa_feil_emne(request, pk):
    """«Øv på feil» for et helt emne på S4 og S12: fortsetter emnets øving eller starter en ny (FR-22, story 7.2)."""
    objekt = hent_egen(Emne, pk, request.user)
    okt = start_eller_fortsett_okt(emne=objekt)
    if okt is None:
        return redirect("studier:emne", pk=objekt.pk)
    return _fortsett(okt)


def _okt_kontekst(okt, siste):
    """Tittel, Tilbake og brødsmuler for en side i økten, ut fra omfanget (AD-6).

    Med notat: Oversikt › emne › notat › `siste`. Ved øving for et emne:
    Oversikt › emne › `siste`, og Tilbake går til emnet.
    """
    return {
        "notat": okt.notat,
        "omfang_navn": okt_omfang(okt).navn,
        **_emne_kontekst(okt.emne, siste, notat=okt.notat),
    }


def _dekning(notat):
    """Dekningsgraden til kortet på S7, med nivåene i rekkefølgen fra `Vanskelighetsgrad`."""
    dekning = dekningsgrad.for_notat(notat)
    return {
        "total": dekning.total,
        "nivaer": [
            {
                "navn": nivaa.label,
                "andel": dekning.nivaer[nivaa],
                "gjort": nivaa in dekning.gjorte,
            }
            for nivaa in Vanskelighetsgrad
        ],
    }


@require_http_methods(["GET", "HEAD", "POST"])
def notat(request, pk):
    """S7: dekningsgraden (FR-24), quizkortene, skjemaet for ny quiz (FR-11) og historikken (FR-26). POST lager eller gjenbruker jobben (FR-14)."""
    objekt = hent_egen(Notat, pk, request.user)
    if request.method == "POST":
        form = NyQuizForm(request.POST)
        if form.is_valid():
            jobb = opprett_jobb(
                objekt,
                form.cleaned_data["vanskelighetsgrad"],
                form.cleaned_data["antall"],
            )
            if jobb.zipopplasting_id is not None:
                # Notatets quiz lages fra en ZIP: den køen drives bare av S8b (FR-33).
                return redirect("studier:zip", pk=jobb.zipopplasting_id)
            return redirect("studier:jobb", pk=jobb.pk)
    else:
        form = NyQuizForm()
    return _vis_notat(request, objekt, form)


@require_POST
def endre_notatnavn(request, pk):
    """«Gi nytt navn» på S7 (FR-32). Feil vises ved feltet på S7, ellers tilbake til S7."""
    objekt = hent_egen(Notat, pk, request.user)
    navn_form = NotatNavnForm(request.POST)
    if navn_form.is_valid():
        gi_notat_nytt_navn(objekt, navn_form.cleaned_data["navn"])
        return redirect("studier:notat", pk=objekt.pk)
    return _vis_notat(request, objekt, NyQuizForm(), navn_form)


def _sammendrag_tilstand(sammendrag):
    """«mangler» (eldre notat), «lager» (`venter` eller `lager`), «ferdig» eller «feilet»."""
    if sammendrag is None:
        return "mangler"
    if sammendrag.status in (Sammendragstatus.FERDIG, Sammendragstatus.FEILET):
        return sammendrag.status
    return "lager"


def _sammendrag_kontekst(notat_objekt, sammendrag, vent=False):
    """Konteksten til kortet «Sammendrag og begreper» på S7 (FR-36)."""
    tilstand = _sammendrag_tilstand(sammendrag)
    kontekst = {
        "notat": notat_objekt,
        "sammendrag": sammendrag,
        "tilstand": tilstand,
        "vent": vent,
        "ingen_serverkontakt": feilmeldinger.INGEN_SERVERKONTAKT,
    }
    if tilstand == "ferdig":
        # Modellen som laget sammendraget, aldri gjeldende innstilling (AD-11).
        kontekst["modellnavn"] = ki.visningsnavn(sammendrag.modell)
        kontekst["lang"] = _lang(sammendrag.sprak)
        kontekst["testmodus_tekst"] = feilmeldinger.TESTMODUS_SAMMENDRAG
    elif tilstand == "feilet":
        kontekst["feilmelding"] = feilmeldinger.sammendrag_feilet(
            sammendrag.feilkode, sammendrag.notat.filtype
        )
    return kontekst


def _hent_sammendrag(notat_objekt):
    return Sammendrag.objects.filter(notat=notat_objekt).first()


@require_POST
def sammendrag(request, pk):
    """«Lag sammendrag» og «Prøv igjen» i kortet på S7, og på S8b med `zip` (FR-36).

    Lager raden, eller setter en feilet rad tilbake til `venter`, og sender
    tilbake til S7, eller til S8b når `zip` er en egen ZIP-opplasting med notatet.
    Virker uten JavaScript, men selve genereringen krever det (AD-13).
    """
    objekt = hent_egen(Notat, pk, request.user)
    prov_igjen(objekt)
    zip_id = request.POST.get("zip")
    if zip_id:
        opplasting = hent_egen_eller_none(Zipopplasting, zip_id, request.user)
        if opplasting is not None and opplasting.jobber.filter(notat=objekt).exists():
            return redirect("studier:zip", pk=opplasting.pk)
    return redirect(reverse("studier:notat", args=[objekt.pk]) + "#sammendrag")


@require_POST
def sammendrag_steg(request, pk):
    """Kjører ett steg av sammendraget og gir fragmentet til kortet på S7 (FR-36).

    `vist` er tilstanden kortet sist viste. Er den uendret, byttes bare
    spørreelementet. Er notatet slettet, gis et sluttfragment med status 200.
    Et annens notat gir det samme, så svaret ikke viser om notatet finnes.
    """
    objekt = hent_egen_uten_404(Notat, pk, request.user)
    if objekt is None:
        return render(
            request,
            "studier/_sammendrag_slutt.html",
            {"melding": feilmeldinger.SAMMENDRAG_FINNES_IKKE},
        )
    rad = _hent_sammendrag(objekt)
    kjort = kjor_sammendrag(rad.pk) if rad is not None else False
    rad = _hent_sammendrag(objekt)
    kontekst = _sammendrag_kontekst(objekt, rad, vent=not kjort)
    kontekst["endret"] = kontekst["tilstand"] != request.POST.get("vist")
    return render(request, "studier/_sammendrag_steg.html", kontekst)


@require_http_methods(["GET", "HEAD", "POST"])
def slett_notat(request, pk):
    """S13b: GET viser bekreftelsen, POST sletter notatet og sender til emnet (S4) (FR-10).

    S4 viser da en statusmelding om at notatet er slettet.
    """
    objekt = hent_egen(Notat, pk, request.user)
    if request.method == "POST":
        slett_notat_tjeneste(objekt)
        # Statusmeldingen vises én gang på S4 (partials/meldinger.html).
        messages.success(request, f"Notatet «{objekt.navn}» er slettet.")
        return redirect("studier:emne", pk=objekt.emne_id)
    return render(
        request,
        "studier/slett_notat.html",
        {
            "notat": objekt,
            "antall_quizer": objekt.quizer.count(),
            **_emne_kontekst(objekt.emne, "Slett notat", notat=objekt),
        },
    )


def _i_feilbank_eller_oving(quiz):
    """Sann hvis et spørsmål i quizen har en åpen feilbankrad eller står i en øving."""
    if Feilbankrad.objects.filter(
        sporsmal__quiz=quiz, laert_tidspunkt__isnull=True
    ).exists():
        return True
    ider = set(quiz.sporsmal.values_list("pk", flat=True))
    ovinger = Okt.objects.filter(emne_id=quiz.notat.emne_id, type=Okttype.OVING).filter(
        Q(notat__isnull=True) | Q(notat_id=quiz.notat_id)
    )
    return any(
        rad["sporsmal"] in ider
        for innhold in ovinger.values_list("innhold", flat=True)
        for rad in innhold
    )


def _hva_slettes(antall_sporsmal, antall_levert, har_pabegynt):
    """For eksempel «quizen med de 10 spørsmålene, historikken for quizen med 2 leverte forsøk og forsøket som er påbegynt»."""
    deler = [f"quizen med de {antall_sporsmal} spørsmålene"]
    if antall_levert:
        forsok = "levert forsøk" if antall_levert == 1 else "leverte forsøk"
        deler.append(f"historikken for quizen med {antall_levert} {forsok}")
    if har_pabegynt:
        deler.append("forsøket som er påbegynt")
    if len(deler) == 1:
        return deler[0]
    return f"{', '.join(deler[:-1])} og {deler[-1]}"


@require_http_methods(["GET", "HEAD", "POST"])
def slett_quiz(request, pk):
    """S13c: GET viser bekreftelsen, POST sletter quizen og sender til notatet (S7) (FR-34).

    S7 viser da en statusmelding om at quizen er slettet. Teksten på S13c nevner
    bare det som finnes: leverte og påbegynte forsøk, og feilbanken og øvingene.
    """
    objekt = hent_egen(Quiz, pk, request.user)
    antall_sporsmal = objekt.sporsmal.count()
    # Som overskriften på quizkortet, for eksempel «Lett, 10 spørsmål».
    navn = f"{objekt.get_vanskelighetsgrad_display()}, {antall_sporsmal} spørsmål"
    laget = datofilter(timezone.localtime(objekt.opprettet), "j. F Y")
    notat_objekt = objekt.notat
    if request.method == "POST":
        slett_quiz_tjeneste(objekt)
        # Statusmeldingen vises én gang på S7 (partials/meldinger.html).
        messages.success(request, f"Quizen «{navn}» fra {laget} er slettet.")
        return redirect("studier:notat", pk=notat_objekt.pk)
    forsok = objekt.okter.filter(type=Okttype.FORSOK)
    return render(
        request,
        "studier/slett_quiz.html",
        {
            "quiz": objekt,
            "quiznavn": navn,
            "laget": laget,
            "notat": notat_objekt,
            "hva_slettes": _hva_slettes(
                antall_sporsmal,
                forsok.filter(status=Oktstatus.LEVERT).count(),
                forsok.filter(status=Oktstatus.PABEGYNT).exists(),
            ),
            "i_feilbank_eller_oving": _i_feilbank_eller_oving(objekt),
            **_emne_kontekst(notat_objekt.emne, "Slett quiz", notat=notat_objekt),
        },
    )


def _vis_notat(request, objekt, form, navn_form=None):
    """S7 med skjemaet for ny quiz og skjemaet for nytt navn (FR-32)."""
    if navn_form is None:
        navn_form = NotatNavnForm(initial={"navn": objekt.navn})
    # `har_levert` gir «Ta på nytt» i stedet for «Ta quiz» på kortet (FR-20).
    levert_forsok = Okt.objects.filter(
        quiz=OuterRef("pk"), type=Okttype.FORSOK, status=Oktstatus.LEVERT
    )
    # Uten spørsmål som ikke er meldt, kan quizen ikke startes (FR-31).
    ikke_meldt = Sporsmal.objects.ikke_meldt().filter(quiz=OuterRef("pk"))
    quizer = list(
        objekt.quizer.annotate(
            antall_sporsmal=Count("sporsmal"),
            har_levert=Exists(levert_forsok),
            har_ikke_meldt=Exists(ikke_meldt),
        ).order_by("-opprettet", "-pk")
    )
    pabegynte = {
        okt.quiz_id: okt
        for okt in egne(Okt, request.user)
        .filter(notat=objekt, type=Okttype.FORSOK, status=Oktstatus.PABEGYNT)
        .prefetch_related(
            Prefetch("svar", queryset=Svar.objects.only("okt_id", "sporsmal_id"))
        )
    }
    for quiz in quizer:
        # Modellen som laget quizen, aldri gjeldende innstilling (AD-11).
        quiz.modellnavn = ki.visningsnavn(quiz.modell)
        pabegynt = pabegynte.get(quiz.pk)
        if pabegynt is not None:
            quiz.fremdrift = fremdrift_tekst(
                pabegynt.innhold, {svar.sporsmal_id for svar in pabegynt.svar.all()}
            )
        quiz.alle_meldt = not quiz.har_ikke_meldt and pabegynt is None
    # Brukertest 6.5, F5: de eldste quizene står bak en lukket «Vis eldre quizer», så siden
    # ikke blir lang. Den er lukket også når en av dem er påbegynt: en ny quiz starter av seg
    # selv, så nesten alle har et påbegynt forsøk, og S3 har «Fortsett der du slapp».
    quizer_nye = quizer[:QUIZER_SYNLIGE]
    quizer_eldre = quizer[QUIZER_SYNLIGE:]
    # Historikken: bare leverte forsøk, nyeste først. Aldri påbegynte eller øving (FR-26, AD-6).
    historikk = list(
        egne(Okt, request.user)
        .filter(notat=objekt, type=Okttype.FORSOK, status=Oktstatus.LEVERT)
        .order_by("-levert_tidspunkt", "-pk")
    )
    # Quizene er alt hentet til kortene, så raden får samme nivå og antall som kortet.
    quiz_per_pk = {quiz.pk: quiz for quiz in quizer}
    for okt in historikk:
        okt.quiz = quiz_per_pk[okt.quiz_id]
    # En rad som har stått for lenge, settes til `feilet`/`timeout` før visningen (FR-15).
    sammendrag_rad = _hent_sammendrag(objekt)
    if sammendrag_rad is not None and sammendrag_rad.status == Sammendragstatus.LAGER:
        utlop(sammendrag_rad.pk)
        sammendrag_rad.refresh_from_db()
    return render(
        request,
        "studier/notat.html",
        {
            "notat": objekt,
            "form": form,
            "nivaer": NyQuizForm.base_fields["vanskelighetsgrad"].choices,
            "quizer": quizer,
            "quizer_nye": quizer_nye,
            "quizer_eldre": quizer_eldre,
            "testmodus_forhandslagret": feilmeldinger.TESTMODUS_FORHANDSLAGRET,
            "aktiv_jobb": aktiv_jobb(objekt),
            "ov": _ov_knapp(objekt, request.user),
            "dekning": _dekning(objekt),
            "historikk": historikk,
            "navn_form": navn_form,
            # Kortet «Sammendrag og begreper» (FR-36). `notat` er det samme objektet.
            **_sammendrag_kontekst(objekt, sammendrag_rad),
            **_emne_kontekst(objekt.emne, objekt.navn),
        },
    )


# De tre stegene på S8, i rekkefølge, med statusen som betyr at steget pågår.
_STEG = (
    (Jobbstatus.LESER, "Leser filen"),
    (Jobbstatus.LAGER, "Lager spørsmål"),
    (Jobbstatus.SJEKKER, "Sjekker quizen"),
)
_IKONER = {"ferdig": "✓", "pågår": "…", "venter": "○"}
# Hvor langt fåret har kommet på S8 (MAG-10): før start, per steg som pågår, og ferdig.
# «Lager spørsmål» tar mest tid, så fåret står midt på ruten mens det pågår.
_PROSENT = {-1: 0, 0: 15, 1: 50, 2: 85, 3: 100}
# Feilkodene der S8 sier at filen er lagret (spec 2.5, B3).
_FIL_ER_LAGRET_KODER = (Feilkode.FORMAT, Feilkode.API_FEIL, Feilkode.API_NOKKEL)


def _fremdrift_kontekst(jobb, vent=False):
    rekkefolge = [status for status, _ in _STEG]
    if jobb.status == Jobbstatus.FERDIG:
        naa = len(_STEG)
    elif jobb.status in rekkefolge:
        naa = rekkefolge.index(jobb.status)
    else:
        naa = -1
    steg = []
    for nr, (_, tekst) in enumerate(_STEG):
        tilstand = "ferdig" if nr < naa else "pågår" if nr == naa else "venter"
        steg.append({"tekst": tekst, "tilstand": tilstand, "ikon": _IKONER[tilstand]})
    kontekst = {"jobb": jobb, "steg": steg, "vent": vent, "prosent": _PROSENT[naa]}
    if jobb.status == Jobbstatus.FEILET:
        kontekst["feilmelding"] = feilmeldinger.generering_feilet(
            jobb.feilkode, jobb.notat.filtype
        )
        # Ikke for timeout (teksten sier det selv) eller koder som ber om ny opplasting.
        if jobb.feilkode in _FIL_ER_LAGRET_KODER:
            kontekst["fil_er_lagret"] = feilmeldinger.FIL_ER_LAGRET
    return kontekst


@require_http_methods(["GET", "HEAD"])
def jobb(request, pk):
    """S8: fremdriften. HTMX driver ett steg om gangen via `steg`.

    Ved feil står kodens tekst og «Prøv igjen», som virker uten JavaScript.
    """
    objekt = hent_egen(Genereringsjobb, pk, request.user)
    notat_objekt = objekt.notat
    # Setter jobben til `feilet`/`timeout` hvis fristen er ute (FR-15).
    aktiv_jobb(notat_objekt)
    objekt.refresh_from_db()
    if objekt.status == Jobbstatus.FERDIG:
        return redirect("studier:notat", pk=objekt.notat_id)
    return render(
        request,
        "studier/jobb.html",
        {
            **_fremdrift_kontekst(objekt),
            **_emne_kontekst(notat_objekt.emne, "Lager quiz", notat=notat_objekt),
            "ingen_serverkontakt": feilmeldinger.INGEN_SERVERKONTAKT,
        },
    )


def _sluttfragment(request):
    """Svaret når jobben ikke finnes lenger, for eksempel fordi notatet er slettet."""
    return render(
        request,
        "studier/_slutt.html",
        {"melding": feilmeldinger.NOTAT_FINNES_IKKE},
    )


@require_POST
def steg(request, pk):
    """Kjører ett steg og gir fremdriftsfragmentet. En ferdig jobb gir `HX-Redirect` til S9,
    eller til S7 hvis quizen er slettet.

    `vist` er statusen siden sist viste. Er den uendret, byttes ikke #fremdrift.
    Finnes ikke jobben (aldri, eller slettet med notatet, også midt i et steg),
    gis et sluttfragment med status 200. En annens jobb gir det samme, så svaret
    ikke viser om jobben finnes.
    """
    objekt = hent_egen_uten_404(Genereringsjobb, pk, request.user)
    if objekt is None:
        return _sluttfragment(request)
    kjort = kjor_steg(objekt.pk)
    try:
        objekt.refresh_from_db()
    except Genereringsjobb.DoesNotExist:
        return _sluttfragment(request)
    # #fremdrift byttes bare når statusen er en annen enn den siden viser.
    endret = objekt.status != request.POST.get("vist") or objekt.status in (
        Jobbstatus.FERDIG,
        Jobbstatus.FEILET,
    )
    svar = render(
        request,
        "studier/_fremdrift.html",
        {**_fremdrift_kontekst(objekt, vent=not kjort), "endret": endret},
    )
    if objekt.status == Jobbstatus.FERDIG:
        quiz = Quiz.objects.filter(jobb=objekt).first()
        if quiz is None:
            # Quizen er slettet etterpå (FR-34): gammel S8-fane går til notatet.
            messages.info(request, "Quizen er slettet.")
            svar["HX-Redirect"] = reverse("studier:notat", args=[objekt.notat_id])
            return svar
        forsok = Okt.objects.filter(quiz=quiz, type=Okttype.FORSOK)
        if (
            forsok.filter(status=Oktstatus.LEVERT).exists()
            and not forsok.filter(status=Oktstatus.PABEGYNT).exists()
        ):
            # Gammel S8-fane etter levering: ikke lag et nytt forsøk.
            svar["HX-Redirect"] = reverse("studier:notat", args=[quiz.notat_id])
            return svar
        # Quizen åpnes på spørsmål 1. En annen fane som spør etterpå, får samme økt.
        okt = start_eller_fortsett_okt(quiz)
        if okt is None:
            # Alle spørsmålene er meldt som feil (FR-31): ingen økt å åpne.
            svar["HX-Redirect"] = reverse("studier:notat", args=[quiz.notat_id])
            return svar
        svar["HX-Redirect"] = reverse("studier:sporsmal", args=[okt.pk, 1])
    return svar


def _zip_rader(opplasting):
    """Ett element per notat fra ZIP-en, i rekkefølgen fra ZIP-en, med notatets siste jobb og sammendraget.

    Notatene finnes via jobbene, så et notat som er slettet, er ikke med.
    """
    siste = {}
    for jobb in opplasting.jobber.select_related("notat").order_by("pk"):
        siste[jobb.notat_id] = jobb
    sammendrag = sammendrag_for_notater(list(siste))
    rader = []
    for jobb in siste.values():
        if jobb.status in SLUTTSTATUSER:
            tilstand = jobb.status
        elif jobb.status == Jobbstatus.VENTER:
            tilstand = "venter"
        else:
            tilstand = "pagar"
        rad_sammendrag = sammendrag.get(jobb.notat_id)
        rader.append(
            {
                "jobb": jobb,
                "notat": jobb.notat,
                "tilstand": tilstand,
                "sammendrag": rad_sammendrag,
                "sammendrag_tilstand": _sammendrag_tilstand(rad_sammendrag),
            }
        )
    return rader


def _gjeldende(rader):
    """Det som skal kjøres nå, som `(jobb, sammendrag)` der bare ett er satt, eller `None`.

    Alle quizene først: en jobb som er i gang, ellers den første som venter.
    Deretter sammendragene: et som er i gang, ellers det første som venter. Slik
    kjøres ett KI-kall om gangen, og et sammendrag som henger eller tar lang tid,
    holder aldri igjen quizene (FR-33, FR-36).
    """
    for tilstand in ("pagar", "venter"):
        for rad in rader:
            if rad["tilstand"] == tilstand:
                return rad["jobb"], None
    for status in (Sammendragstatus.LAGER, Sammendragstatus.VENTER):
        for rad in rader:
            if rad["sammendrag"] is not None and rad["sammendrag"].status == status:
                return None, rad["sammendrag"]
    return None


def _sammendrag_status(rad):
    """Statusen til sammendraget slik den står i signaturen: `venter` og `lager` skilles."""
    return rad["sammendrag"].status if rad["sammendrag"] is not None else "mangler"


def _signatur(rad):
    return f"{rad['jobb'].pk}:{rad['jobb'].status}:{_sammendrag_status(rad)}"


def _zip_kontekst(opplasting, rader, vent=False, vist=None):
    """Konteksten til S8b. `vist` er signaturen siden viste før dette steget.

    Med `vist` (fra `zip_steg`) får bare radene som er endret, `endret`. En quiz
    som nettopp har feilet, får `varsle` (role="alert") og fokus på «Prøv igjen»,
    som S8. Et sammendrag som nettopp har feilet, får `varsle_sammendrag`, men
    fokus flyttes ikke. Statuslinjen i aria-live-regionen sier hva som er endret.
    Uten `vist` (GET) varsles alle feilede rader, men fokus flyttes bare når
    ingen jobber er igjen.
    """
    vist_sett = set((vist or "").split(",")) if vist is not None else None
    # Hva siden viste for hver jobb: {jobb-pk: (status, sammendragstatus)}.
    forrige = {}
    for signatur in vist_sett or ():
        deler = signatur.split(":")
        if len(deler) == 3:
            forrige[deler[0]] = (deler[1], deler[2])
    endringer = []
    for rad in rader:
        if rad["tilstand"] == "pagar":
            rad.update(_fremdrift_kontekst(rad["jobb"]))
        elif rad["tilstand"] == Jobbstatus.FEILET:
            rad["feilmelding"] = feilmeldinger.generering_feilet(
                rad["jobb"].feilkode, rad["jobb"].notat.filtype
            )
        if rad["sammendrag_tilstand"] == "feilet":
            # Uten «Prøv igjen.» på slutten, fordi knappen står rett under.
            rad["sammendrag_feilmelding"] = feilmeldinger.sammendrag_feilet(
                rad["sammendrag"].feilkode, rad["sammendrag"].notat.filtype
            ).removesuffix(" Prøv igjen.")
        rad["endret"] = vist_sett is None or _signatur(rad) not in vist_sett
        gammel = forrige.get(str(rad["jobb"].pk))
        # Quizen og sammendraget sammenlignes hver for seg med det siden viste.
        quiz_endret = (
            vist_sett is None or gammel is None or gammel[0] != rad["jobb"].status
        )
        rad["sammendrag_endret"] = (
            vist_sett is None or gammel is None or gammel[1] != _sammendrag_status(rad)
        )
        rad["quiz_endret"] = quiz_endret
        rad["varsle"] = quiz_endret and rad["tilstand"] == Jobbstatus.FEILET
        rad["varsle_sammendrag"] = (
            rad["sammendrag_endret"] and rad["sammendrag_tilstand"] == "feilet"
        )
        if vist_sett is not None and rad["endret"]:
            endringer.append(rad)
    antall_ferdig = sum(rad["tilstand"] == Jobbstatus.FERDIG for rad in rader)
    antall_sammendrag = sum(rad["sammendrag_tilstand"] == "ferdig" for rad in rader)
    # Et notat uten sammendrag (fra før FR-36) telles ikke med.
    med_sammendrag = sum(rad["sammendrag_tilstand"] != "mangler" for rad in rader)
    i_gang = any(
        rad["tilstand"] in ("pagar", "venter") or rad["sammendrag_tilstand"] == "lager"
        for rad in rader
    )
    varslet = [rad for rad in rader if rad["varsle"]]
    if varslet and (vist_sett is not None or not i_gang):
        varslet[0]["fokus"] = True
    melding = ""
    if endringer:
        rad = endringer[-1]
        if rad["sammendrag_endret"] and not rad["quiz_endret"]:
            tekst = {
                Sammendragstatus.FERDIG: "Sammendraget er klart",
                Sammendragstatus.FEILET: "Sammendraget ble ikke laget",
                Sammendragstatus.LAGER: "Lager sammendrag",
            }.get(_sammendrag_status(rad), "Sammendraget venter")
        elif rad["tilstand"] == Jobbstatus.FERDIG:
            tekst = "Quizen er klar"
        elif rad["tilstand"] == Jobbstatus.FEILET:
            tekst = "Quizen ble ikke laget"
        elif rad["tilstand"] == "pagar":
            tekst = next(
                (steg["tekst"] for steg in rad["steg"] if steg["tilstand"] == "pågår"),
                "Starter",
            )
        else:
            tekst = "Venter"
        melding = f"{rad['notat'].navn}: {tekst}."
    return {
        "opplasting": opplasting,
        "rader": rader,
        "antall_ferdig": antall_ferdig,
        "antall_sammendrag": antall_sammendrag,
        "med_sammendrag": med_sammendrag,
        "i_gang": i_gang,
        "vent": vent,
        "melding": melding,
        # Det siden sist viste. Bare endrede rader byttes (som på S8).
        "signatur": ",".join(_signatur(rad) for rad in rader),
    }


def _alt_klart(opplasting, rader):
    """Alle quizene og sammendragene er laget og ingen filer ble hoppet over: da går siden til emnet (S4).

    Et notat uten sammendrag (lastet opp før FR-36) holder ikke siden igjen.
    """
    return (
        bool(rader)
        and all(rad["tilstand"] == Jobbstatus.FERDIG for rad in rader)
        and all(rad["sammendrag_tilstand"] in ("ferdig", "mangler") for rad in rader)
        and not opplasting.overhoppet
    )


def _kjor_gjeldende(gjeldende):
    """Kjører ett steg av det `_gjeldende` ga. Gir `True` hvis et steg ble kjørt."""
    if gjeldende is None:
        return False
    jobb, rad = gjeldende
    if jobb is not None:
        return kjor_steg(jobb.pk)
    return kjor_sammendrag(rad.pk)


@require_http_methods(["GET", "HEAD", "POST"])
def zip_fremdrift(request, pk):
    """S8b: quizene og sammendragene for notatene fra en ZIP, ett steg om gangen via `zip_steg` (FR-33, FR-36).

    POST med `notat` er «Prøv igjen» for en jobb som feilet, og virker uten
    JavaScript. Er alle quizene og sammendragene laget og ingen filer hoppet
    over, sendes brukeren til emnet (S4).
    """
    opplasting = hent_egen(Zipopplasting, pk, request.user)
    if request.method == "POST":
        notat_objekt = hent_egen(Notat, request.POST.get("notat"), request.user)
        siste = opplasting.jobber.filter(notat=notat_objekt).order_by("-pk").first()
        if siste is None:
            raise Http404("Fant ikke siden.")
        # Bare en jobb som har feilet, prøves igjen. Et gammelt skjema lager ingen ny jobb.
        if siste.status == Jobbstatus.FEILET:
            jobb = opprett_jobb(
                notat_objekt,
                opplasting.vanskelighetsgrad,
                opplasting.antall,
                zipopplasting=opplasting,
            )
            if jobb.zipopplasting_id != opplasting.pk:
                # Notatet har alt en jobb startet fra S7: vis den på S8.
                return redirect("studier:jobb", pk=jobb.pk)
        return redirect("studier:zip", pk=opplasting.pk)
    # Setter en jobb eller et sammendrag som har stått for lenge, til `feilet`/`timeout` (FR-15).
    rader = _zip_rader(opplasting)
    gjeldende = _gjeldende(rader)
    if gjeldende is not None and gjeldende[0] is not None:
        aktiv_jobb(gjeldende[0].notat)
    # Alle sammendrag som er i gang, fordi de først får tur etter quizene.
    for rad in rader:
        if (
            rad["sammendrag"] is not None
            and rad["sammendrag"].status == Sammendragstatus.LAGER
        ):
            utlop(rad["sammendrag"].pk)
    rader = _zip_rader(opplasting)
    if _alt_klart(opplasting, rader):
        return redirect("studier:emne", pk=opplasting.emne_id)
    return render(
        request,
        "studier/zip.html",
        {
            **_zip_kontekst(opplasting, rader),
            **_emne_kontekst(opplasting.emne, "Lager quizer og sammendrag"),
            "ingen_serverkontakt": feilmeldinger.INGEN_SERVERKONTAKT,
        },
    )


@require_POST
def zip_steg(request, pk):
    """Kjører ett steg av gjeldende jobb eller sammendrag og gir fremdriftsfragmentet for ZIP-en (FR-33, FR-36).

    Bruker `kjor_steg` og `kjor_sammendrag`, som S8 og S7. Når ingenting er
    igjen og alt er klart, gis `HX-Redirect` til emnet. Er ZIP-opplastingen
    slettet med emnet, eller er den en annens, gis sluttfragmentet.
    """
    opplasting = hent_egen_uten_404(Zipopplasting, pk, request.user)
    if opplasting is None:
        return _sluttfragment(request)
    kjort = _kjor_gjeldende(_gjeldende(_zip_rader(opplasting)))
    rader = _zip_rader(opplasting)
    vist = request.POST.get("vist", "")
    kontekst = _zip_kontekst(opplasting, rader, vent=not kjort, vist=vist)
    kontekst["endret"] = kontekst["signatur"] != vist
    svar = render(request, "studier/_zip_fremdrift.html", kontekst)
    if _alt_klart(opplasting, rader):
        svar["HX-Redirect"] = reverse("studier:emne", args=[opplasting.emne_id])
    return svar


@require_POST
def start_quiz(request, pk):
    """«Ta quiz» og «Ta på nytt» på S7 og S11: fortsetter det påbegynte forsøket eller starter et nytt (AD-6, FR-20).

    Er alle spørsmålene meldt og ingen forsøk påbegynt, lages ingenting, og S7 vises (FR-31).
    """
    quiz = hent_egen(Quiz, pk, request.user)
    okt = start_eller_fortsett_okt(quiz)
    if okt is None:
        return redirect("studier:notat", pk=quiz.notat_id)
    return _fortsett(okt)


_NORSK = {"nb", "no", "nn"}


def _lang(sprak):
    """`lang`-verdien for spørsmål og alternativer. Tom for norsk, som sidemalen har."""
    hoved = (sprak or "").split("-")[0].lower()
    return "" if not hoved or hoved in _NORSK else sprak


def _vis_sporsmal(request, okt, nr, feil=False):
    """S9 for spørsmål `nr`. Aldri `er_riktig` eller `begrunnelse` i konteksten (AD-20)."""
    rad = element(okt, nr)
    sporsmal = (
        egne(Sporsmal, request.user)
        .select_related("quiz")
        .only("pk", "tekst", "quiz__modell", "quiz__sprak")
        .get(pk=rad["sporsmal"])
    )
    tekster = dict(
        egne(Alternativ, request.user)
        .filter(pk__in=rad["alternativer"])
        .values_list("pk", "tekst")
    )
    # Rekkefølgen kommer fra den stokkede listen, aldri fra databasen.
    alternativer = [{"id": pk, "tekst": tekster[pk]} for pk in rad["alternativer"]]
    valgt = (
        egne(Svar, request.user)
        .filter(okt=okt, sporsmal_id=sporsmal.pk)
        .values_list("alternativ_id", flat=True)
        .first()
    )
    antall = len(okt.innhold)
    posisjon = f"Spørsmål {nr} av {antall}"
    er_oving = okt.type == Okttype.OVING
    siste = f"Øv på feil – {posisjon}" if er_oving else posisjon
    return render(
        request,
        "studier/sporsmal.html",
        {
            "okt": okt,
            "nr": nr,
            "antall": antall,
            "posisjon": posisjon,
            "er_oving": er_oving,
            "sporsmalstekst": sporsmal.tekst,
            "alternativer": alternativer,
            "valgt": valgt,
            "lang": _lang(sporsmal.quiz.sprak),
            "modellnavn": ki.visningsnavn(sporsmal.quiz.modell),
            "feilmelding": feilmeldinger.SVAR_IKKE_LAGRET if feil else "",
            **_okt_kontekst(okt, siste),
        },
        status=400 if feil else 200,
    )


@require_http_methods(["GET", "HEAD", "POST"])
def sporsmal(request, pk, nr):
    """S9: ett spørsmål. POST lagrer svaret (hvis valgt) og går til Forrige, Neste eller S10 (AD-13).

    Virker uten JavaScript. Neste på siste spørsmål og «Se over og lever» går til S10.
    """
    okt = hent_egen(Okt, pk, request.user)
    rad = element(okt, nr)
    if rad is None:
        raise Http404("Fant ikke siden.")
    resultat_url = reverse("studier:resultat", args=[okt.pk])
    if okt.status != Oktstatus.PABEGYNT:
        return redirect(resultat_url)
    if request.method != "POST":
        return _vis_sporsmal(request, okt, nr)

    lever_url = reverse("studier:lever", args=[okt.pk])
    retning = request.POST.get("retning")
    if retning not in ("forrige", "neste", "lever"):
        return HttpResponseBadRequest("Ukjent retning.")
    alternativ_id = request.POST.get("alternativ")
    if alternativ_id:
        alternativ = hent_egen(Alternativ, alternativ_id, request.user)
        if alternativ.pk not in rad["alternativer"]:
            return _vis_sporsmal(request, okt, nr, feil=True)
        sporsmal_objekt = hent_egen(Sporsmal, rad["sporsmal"], request.user)
        try:
            lagre_svar(okt, sporsmal_objekt, alternativ)
        except OktErLevert:
            return redirect(resultat_url)
        except SvarAvvist:
            return _vis_sporsmal(request, okt, nr, feil=True)
    if retning == "forrige":
        return redirect("studier:sporsmal", pk=okt.pk, nr=max(nr - 1, 1))
    if retning == "lever" or nr >= len(okt.innhold):
        return redirect(lever_url)
    return redirect("studier:sporsmal", pk=okt.pk, nr=nr + 1)


def _vis_lever(request, okt, ubesvarte_nr=None, alert=False):
    """S10: lenkene, «Lever»-knappen og teksten om ubesvarte spørsmål."""
    svart = besvarte(okt)
    sporsmal_liste = [
        {
            "nr": nr,
            "besvart": rad["sporsmal"] in svart,
            "url": reverse("studier:sporsmal", args=[okt.pk, nr]),
        }
        for nr, rad in enumerate(okt.innhold, start=1)
    ]
    ubesvarte_nr = (
        ubesvarte_nr
        if ubesvarte_nr is not None
        else [s["nr"] for s in sporsmal_liste if not s["besvart"]]
    )
    # Numrene i meldingen er lenker til spørsmålene (D4, MAG-07).
    ubesvarte = [
        {"nr": nr, "url": reverse("studier:sporsmal", args=[okt.pk, nr])}
        for nr in ubesvarte_nr
    ]
    return render(
        request,
        "studier/lever.html",
        {
            "okt": okt,
            "sporsmal_liste": sporsmal_liste,
            "ubesvarte": ubesvarte,
            "er_oving": okt.type == Okttype.OVING,
            "lever_hjelp": feilmeldinger.LEVER_HJELP,
            "som_alert": alert,
            **_okt_kontekst(okt, "Se over og lever"),
        },
    )


@require_http_methods(["GET", "HEAD", "POST"])
def lever(request, pk):
    """S10: GET viser lenkene og «Lever». POST leverer når alle er besvart (AD-18)."""
    okt = hent_egen(Okt, pk, request.user)
    resultat_url = reverse("studier:resultat", args=[okt.pk])
    if okt.status != Oktstatus.PABEGYNT:
        return redirect(resultat_url)
    if request.method != "POST":
        return _vis_lever(request, okt)
    try:
        lever_okt(okt)
    except UbesvarteSporsmal as feil:
        return _vis_lever(request, okt, ubesvarte_nr=feil.nr, alert=True)
    return redirect(resultat_url)


@require_http_methods(["GET", "HEAD"])
def resultat(request, pk):
    """S11 og S12-resultatet: poengsum og riktig/feil per spørsmål. Fasit bare for lærte spørsmål (AD-20).

    Fasiten for de andre feil svarene står i `skjult_fasit`, som malen legger i en
    lukket «Se fasit for feil svar» (FR-35). Den står ikke i radene. Spørsmålene som
    ble besvart riktig, står i `riktige_svar`, som malen legger i en lukket
    «Vis riktige svar» med begrunnelse (brukertest 6.5, F2).

    For øving står spørsmålene som ble lært i økten (`hendelse=laert` og fortsatt
    lært), øverst med fasit og begrunnelse. De andre radene får telleren fra
    `Feilbankrad.riktige_pa_rad` (FR-23, AD-18).
    """
    okt = hent_egen(Okt, pk, request.user)
    if okt.status != Oktstatus.LEVERT:
        return redirect("studier:lever", pk=okt.pk)
    svar_per_sporsmal = {
        svar.sporsmal_id: svar
        for svar in egne(Svar, request.user)
        .filter(okt=okt)
        .select_related("alternativ", "sporsmal", "sporsmal__quiz")
        .prefetch_related("sporsmal__alternativer")
    }
    er_oving = okt.type == Okttype.OVING
    # Én spørring for alle radene i økten. Spørsmålene er alt eierkontrollert via svarene.
    feilbank = (
        dict(
            Feilbankrad.objects.filter(
                sporsmal_id__in=list(svar_per_sporsmal)
            ).values_list("sporsmal_id", "riktige_pa_rad")
        )
        if er_oving
        else {}
    )
    rader = []
    laerte = []
    skjult_fasit = []
    riktige_svar = []
    lagt_i = 0
    for nr, rad in enumerate(okt.innhold, start=1):
        svar = svar_per_sporsmal[rad["sporsmal"]]
        sporsmal_objekt = svar.sporsmal
        lagt_i += svar.hendelse == Hendelse.LAGT_I
        lang = _lang(sporsmal_objekt.quiz.sprak)
        meldt = sporsmal_objekt.meldt_tidspunkt is not None
        visning = {
            "nr": nr,
            "tekst": sporsmal_objekt.tekst,
            "svar": svar.alternativ.tekst,
            "riktig": svar.alternativ.er_riktig,
            "lang": lang,
            "fasit": None,
            # FR-31: ✕-rader kan meldes. En meldt rad viser «Meldt som feil».
            "meldt": meldt,
            "kan_meldes": not meldt and not svar.alternativ.er_riktig,
        }
        # Aldri fasit i raden for et meldt spørsmål, heller ikke om det var lært (FR-31).
        synlig = not meldt and fasit_synlig(sporsmal_objekt)
        # Fasit trengs bare i raden (synlig) eller i «Vis riktige svar» (feil svar).
        riktig_fasit = None
        if synlig or not svar.alternativ.er_riktig:
            # Alternativene er hentet på forhånd, så dette gir ingen ny spørring.
            riktig = next(
                (a for a in sporsmal_objekt.alternativer.all() if a.er_riktig), None
            )
            if riktig is not None:
                riktig_fasit = {
                    "tekst": riktig.tekst,
                    "begrunnelse": sporsmal_objekt.begrunnelse,
                }
        fasit = riktig_fasit if synlig else None
        if er_oving:
            visning["laert"] = synlig
            if synlig and svar.hendelse == Hendelse.LAERT:
                # Lært i økten: fasiten står i «Lært»-seksjonen og gjentas ikke i raden.
                laerte.append(
                    {
                        "nr": nr,
                        "tekst": sporsmal_objekt.tekst,
                        "lang": lang,
                        "fasit": fasit,
                    }
                )
            else:
                visning["fasit"] = fasit
            if not synlig:
                riktige = feilbank.get(sporsmal_objekt.pk, 0)
                visning["teller"] = riktige
                visning["prikker"] = [i < riktige for i in range(RIKTIGE_FOR_LAERT)]
        else:
            visning["fasit"] = fasit
        if (
            not svar.alternativ.er_riktig
            and visning["fasit"] is None
            and riktig_fasit is not None
        ):
            # FR-35: bak «Se fasit for feil svar», også for et meldt spørsmål (merket i
            # malen), og for et som er både lært og meldt, fordi raden da ikke har fasit.
            skjult_fasit.append(
                {
                    "nr": nr,
                    "tekst": sporsmal_objekt.tekst,
                    "svar": svar.alternativ.tekst,
                    "lang": lang,
                    "fasit": riktig_fasit,
                    "meldt": meldt,
                }
            )
        if svar.alternativ.er_riktig:
            # Brukertest 6.5 (F2): «Vis riktige svar» viser spørsmålene som ble besvart
            # riktig, med begrunnelse. Et meldt spørsmål er merket i malen.
            riktige_svar.append(
                {
                    "nr": nr,
                    "tekst": sporsmal_objekt.tekst,
                    "svar": svar.alternativ.tekst,
                    "lang": lang,
                    "begrunnelse": sporsmal_objekt.begrunnelse,
                    "meldt": meldt,
                }
            )
        rader.append(visning)
    omfang = okt_omfang(okt)
    # Knappen har samme omfang som økten som ble levert (D4 C, AD-16).
    ov = _ov_knapp(omfang, request.user)
    siste = "Øv på feil – Resultat" if er_oving else "Resultat"
    alle_rader = (
        Feilbankrad.objects.filter(sporsmal__quiz__notat=okt.notat)
        if okt.notat_id is not None
        else Feilbankrad.objects.filter(sporsmal__quiz__notat__emne=okt.emne)
    )
    return render(
        request,
        "studier/resultat.html",
        {
            "har_pabegynt": okt.quiz_id is not None
            and egne(Okt, request.user)
            .filter(quiz_id=okt.quiz_id, type=Okttype.FORSOK, status=Oktstatus.PABEGYNT)
            .exists(),
            "ov": ov,
            "okt": okt,
            "rader": rader,
            "lagt_i_feilbanken": lagt_i,
            "er_oving": er_oving,
            "laerte": laerte,
            "skjult_fasit": skjult_fasit,
            "riktige_svar": riktige_svar,
            "antall_laert": len(laerte),
            "riktige_for_laert": RIKTIGE_FOR_LAERT,
            # Også meldte rader som ikke er lært, teller: da er ikke alt lært (FR-31).
            "feilbank_tom": er_oving
            and not alle_rader.filter(laert_tidspunkt__isnull=True).exists(),
            **_okt_kontekst(okt, siste),
        },
    )


@require_http_methods(["GET", "HEAD", "POST"])
def meld(request, pk, nr):
    """Meld som feil eller uklart (FR-31): GET viser bekreftelsen, POST melder og sender til resultatet.

    Bare for en ✕-rad i en levert økt. Ellers 404, og ingenting endres. Er
    spørsmålet alt meldt, sendes både GET og POST til resultatet.
    """
    okt = hent_egen(Okt, pk, request.user)
    rad = element(okt, nr)
    if okt.status != Oktstatus.LEVERT or rad is None:
        raise Http404("Fant ikke siden.")
    svar = (
        egne(Svar, request.user)
        .filter(okt=okt, sporsmal_id=rad["sporsmal"])
        .select_related("alternativ", "sporsmal__quiz")
        .first()
    )
    if svar is None or svar.alternativ.er_riktig:
        raise Http404("Fant ikke siden.")
    sporsmal_objekt = svar.sporsmal
    resultat_url = reverse("studier:resultat", args=[okt.pk])
    if request.method == "POST":
        meld_sporsmal(sporsmal_objekt)
        return redirect(resultat_url)
    if not Sporsmal.objects.ikke_meldt().filter(pk=sporsmal_objekt.pk).exists():
        return redirect(resultat_url)
    return render(
        request,
        "studier/meld.html",
        {
            "okt": okt,
            "nr": nr,
            "sporsmalstekst": sporsmal_objekt.tekst,
            "lang": _lang(sporsmal_objekt.quiz.sprak),
            "resultat_url": resultat_url,
            **_okt_kontekst(okt, "Meld som feil"),
        },
    )
