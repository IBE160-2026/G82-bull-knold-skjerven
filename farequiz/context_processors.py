"""Felles variabler for alle maler."""

from django.db.models import Count, Prefetch
from django.db.models.functions import Lower
from django.utils.functional import SimpleLazyObject

from ki import er_testmodus
from studier.models import Emne, Genereringsjobb, Notat, Okt, Quiz
from studier.services.okter import okt_omfang
from studier.tilgang import egne


def testmodus(request):
    """Sann når testmodus er på. Eneste kilde er `ki.er_testmodus()`."""
    return {"testmodus": er_testmodus()}


# Sidene i navigasjonspanelet som gjelder et emne, et notat, en økt, en jobb eller en quiz.
# Navnene er URL-navnene i `studier/urls.py`, og `pk` er ID-en i URL-en.
_EMNESIDER = {
    "studier:emne",
    "studier:endre_navn",
    "studier:slett_emne",
    "studier:last_opp",
    "studier:ov_pa_feil_emne",
}
_NOTATSIDER = {
    "studier:notat",
    "studier:endre_notatnavn",
    "studier:slett_notat",
    "studier:ov_pa_feil",
}
_OKTSIDER = {
    "studier:sporsmal",
    "studier:lever",
    "studier:resultat",
    "studier:meld",
}
_JOBBSIDER = {"studier:jobb"}
_QUIZSIDER = {"studier:slett_quiz"}


def navigasjon(request):
    """Navigasjonspanelet til venstre fra `lg` (spec-navigasjonspanel).

    `vis_navigasjon` er sann for innloggede som har godtatt vilkårene, unntatt på S1b.
    `navigasjon` er lat: emnene, notatene og quizene hentes først når malen bruker dem,
    og da i et fast antall spørringer (tre, og én til på sidene for en økt eller en jobb).
    """
    bruker = getattr(request, "user", None)
    side = getattr(getattr(request, "resolver_match", None), "view_name", None)
    vis = (
        bruker is not None
        and bruker.is_authenticated
        and getattr(bruker, "vilkar_godtatt", None) is not None
        and side != "kontoer:vilkar"
    )
    if not vis:
        return {"vis_navigasjon": False}
    return {
        "vis_navigasjon": True,
        "navigasjon": SimpleLazyObject(lambda: _bygg_navigasjon(request)),
    }


class Navigasjon:
    """Emnene med notatene og quizene, og ID-ene til emnet og notatet brukeren står i nå."""

    def __init__(self, emner, aktivt_emne=None, aktivt_notat=None):
        self.emner = emner
        self.aktivt_emne = aktivt_emne
        self.aktivt_notat = aktivt_notat


def _aria_current(aktiv, pa_siden):
    """`page` for lenken til siden man står på (S4 eller S7), `location` for det man står under."""
    if not aktiv:
        return ""
    return "page" if pa_siden else "location"


def _pk(request):
    try:
        return int(request.resolver_match.kwargs["pk"])
    except AttributeError, KeyError, TypeError, ValueError:
        return None


def _aktiv(request, bruker):
    """(emne-ID, notat-ID) for det brukeren står i, avgjort fra URL-en.

    På sidene for en økt eller en jobb brukes omfanget (AD-6). Et notat gir bare
    notat-ID-en her, og emnet finnes fra notatet i treet. Andres data gir ingen treff (AD-8).
    """
    side = request.resolver_match.view_name if request.resolver_match else None
    pk = _pk(request)
    if pk is None:
        return None, None
    if side in _EMNESIDER:
        return pk, None
    if side in _NOTATSIDER:
        return None, pk
    if side in _OKTSIDER:
        okt = egne(Okt, bruker).select_related("notat", "emne").filter(pk=pk).first()
        if okt is None:
            return None, None
        omfang = okt_omfang(okt)
        if isinstance(omfang, Emne):
            return omfang.pk, None
        return omfang.emne_id, omfang.pk
    if side in _JOBBSIDER:
        # En jobb har alltid et notat.
        rad = (
            egne(Genereringsjobb, bruker)
            .filter(pk=pk)
            .values_list("notat__emne_id", "notat_id")
            .first()
        )
        return rad if rad is not None else (None, None)
    if side in _QUIZSIDER:
        # S13c (FR-34): quizen står under notatet sitt.
        rad = (
            egne(Quiz, bruker)
            .filter(pk=pk)
            .values_list("notat__emne_id", "notat_id")
            .first()
        )
        return rad if rad is not None else (None, None)
    return None, None


def _bygg_navigasjon(request):
    bruker = request.user
    quizer = (
        Quiz.objects.only("id", "notat_id", "vanskelighetsgrad", "opprettet")
        .annotate(antall_sporsmal=Count("sporsmal"))
        .order_by("-opprettet", "-pk")
    )
    notater = Notat.objects.only("id", "emne_id", "navn", "opprettet").order_by(
        "-opprettet", "-pk"
    )
    # Samme rekkefølge som S3 (emner), S4 (notater) og S7 (quizer).
    emner = list(
        egne(Emne, bruker)
        .only("id", "navn")
        .order_by(Lower("navn"), "pk")
        .prefetch_related(
            Prefetch("notater", queryset=notater),
            Prefetch("notater__quizer", queryset=quizer),
        )
    )
    aktivt_emne, aktivt_notat = _aktiv(request, bruker)
    side = request.resolver_match.view_name if request.resolver_match else None
    for emne in emner:
        for notat in emne.notater.all():
            notat.aktiv = notat.pk == aktivt_notat
            notat.aria_current = _aria_current(notat.aktiv, side == "studier:notat")
            if notat.aktiv:
                aktivt_emne = emne.pk
    for emne in emner:
        emne.aktiv = emne.pk == aktivt_emne
        emne.aria_current = _aria_current(emne.aktiv, side == "studier:emne")
    return Navigasjon(emner, aktivt_emne, aktivt_notat)
