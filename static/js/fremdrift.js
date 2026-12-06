// S8, S8b og sammendraget på S7: når spørringen fra #spor eller #sammendrag-spor
// feiler (serverfeil eller nettfeil), vises meldingen fra data-feil-server i
// regionen, og spørringen stopper. Teksten kommer fra farequiz/feilmeldinger.py.
(function () {
  function visFeil(region) {
    if (!region) return;
    var melding = document.createElement("p");
    melding.setAttribute("role", "alert");
    melding.className = "mb-2 font-semibold text-error";
    melding.textContent = region.dataset.feilServer;
    while (region.firstChild) region.removeChild(region.firstChild);
    region.appendChild(melding);
  }

  function sporringFeilet(hendelse) {
    var kilde = hendelse.detail && hendelse.detail.elt;
    if (!kilde) return;
    if (kilde.id === "sammendrag-spor") {
      // Bare kortet på S7. Resten av siden virker som før. Hjelpeteksten
      // («Det kan ta opptil to minutter …») byttes med en lenke som laster
      // siden på nytt, og da fortsetter sammendraget der det slapp.
      visFeil(document.getElementById("sammendrag-status"));
      var innhold = document.getElementById("sammendrag-innhold");
      if (innhold) {
        while (innhold.firstChild) innhold.removeChild(innhold.firstChild);
        var avsnitt = document.createElement("p");
        var lenke = document.createElement("a");
        lenke.href = window.location.pathname + "#sammendrag";
        lenke.className = "inline-flex min-h-11 items-center font-semibold underline";
        lenke.textContent = "Last inn siden på nytt";
        lenke.addEventListener("click", function (e) {
          e.preventDefault();
          window.location.reload();
        });
        avsnitt.appendChild(lenke);
        innhold.appendChild(avsnitt);
      }
    } else if (kilde.id === "spor") {
      visFeil(document.getElementById("fremdrift"));
      // Hjelpeteksten og den låste «Lag quiz» gjelder ikke lenger.
      var handlinger = document.getElementById("handlinger");
      if (handlinger) {
        while (handlinger.firstChild) handlinger.removeChild(handlinger.firstChild);
      }
    } else {
      return;
    }
    // Uten spørreelementet går det ingen ny spørring.
    if (kilde.parentNode) kilde.parentNode.removeChild(kilde);
  }

  document.addEventListener("htmx:responseError", sporringFeilet);
  document.addEventListener("htmx:sendError", sporringFeilet);
})();
