/* S7, brukertest 6.5 (F5): de eldre quizene står bak en lukket «Vis eldre quizer».
   Peker adressen på en quiz der inne (#quiz-N fra navigasjonspanelet), åpnes boksen,
   og quizen rulles fram. Uten JavaScript kan boksen åpnes for hånd som før. */
(function () {
  "use strict";

  function apneForAdressen() {
    if (!location.hash) return;
    var mal = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!mal) return;
    var boks = mal.closest("details");
    if (boks && !boks.open) {
      boks.open = true;
      mal.scrollIntoView();
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", apneForAdressen);
  } else {
    apneForAdressen();
  }
  window.addEventListener("hashchange", apneForAdressen);
})();
