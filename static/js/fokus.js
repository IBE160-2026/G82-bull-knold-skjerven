// Flytter fokus til elementet med `autofocus` når siden er lastet (MAR-06, MAR-07, MAR-08).
// Nettlesere ignorerer ofte `autofocus` på elementer som ikke er skjemafelt, og en
// skjermleser leser ikke opp `role="alert"` eller `role="status"` som står på siden
// fra start. Med fokus leses innholdet opp. Uten skriptet gjør nettleseren det den kan.
(function () {
  function fokuser() {
    var maal = document.querySelector("[autofocus]");
    if (!maal) return;
    var aktiv = document.activeElement;
    if (aktiv && aktiv !== document.body && aktiv !== document.documentElement && aktiv !== maal) return;
    if (!maal.hasAttribute("tabindex") && !/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(maal.tagName)) {
      maal.setAttribute("tabindex", "-1");
    }
    maal.focus();
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", fokuser);
  } else {
    fokuser();
  }
})();
