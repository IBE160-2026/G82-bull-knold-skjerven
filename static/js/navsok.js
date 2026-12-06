// Søk i navigasjonspanelet (spec-sok-i-navigasjonspanelet). Feltet står i malen med `hidden`
// og vises her, så uten JavaScript er panelet som før (AD-13). Søket gjelder emnenavn og
// notatnavn. Mens man skriver, vises bare emnene og notatene som passer, og et emne eller
// notat som passer, vises med alt under seg (quizene søkes ikke i, men vises under notatet).
// Det som passer, åpnes, og når feltet tømmes, er det som var åpent før søket, åpent igjen.
// Esc tømmer feltet. Linja under feltet sier «N treff» (antall emne- og notatrader som selv
// passer) eller «Ingen treff». Den oppdateres litt etter siste tastetrykk, så skjermleseren
// ikke leser opp hvert mellomtrinn. Filtreringen skjer med en gang.
(function () {
  var felt = document.getElementById("navsok");
  var status = document.getElementById("navsok-status");
  var boks = felt && felt.closest("[data-navsok-boks]");
  var nav = felt && felt.closest("nav");
  if (!felt || !status || !boks || !nav) return;
  var liste = Array.prototype.slice;
  var ventetid = 400;
  var tidtaker = null;

  // Små bokstaver uten aksenter (é → e). Æ, ø og å skrives om for hånd, og de vanlige
  // skrivemåtene uten norske bokstaver også (oe → o, aa → a). Begge sider normaliseres likt,
  // så «ovelse», «oevelse» og «Øvelse» passer sammen, og «aarsregnskap» finner «årsregnskap».
  function normaliser(tekst) {
    return tekst
      .toLocaleLowerCase("nb")
      .replace(/æ/g, "ae")
      .replace(/ø/g, "o")
      .replace(/å/g, "a")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/oe/g, "o")
      .replace(/aa/g, "a")
      .replace(/\s+/g, " ")
      .trim();
  }

  function navn(li) {
    var lenke = li.querySelector(":scope > a");
    return normaliser(lenke ? lenke.textContent : "");
  }

  function punkter(forelder, type) {
    return liste.call(forelder.querySelectorAll('[data-navsok="' + type + '"]'));
  }

  var emner = punkter(nav, "emne").map(function (li) {
    return {
      li: li,
      navn: navn(li),
      details: li.querySelector(":scope > details"),
      notater: punkter(li, "notat").map(function (nli) {
        return { li: nli, navn: navn(nli), details: nli.querySelector(":scope > details") };
      }),
    };
  });
  var alleDetails = liste.call(nav.querySelectorAll("details"));
  var lagret = null; // Hva som var åpent før søket begynte.

  function settStatus(tekst) {
    clearTimeout(tidtaker);
    tidtaker = setTimeout(function () {
      status.textContent = tekst;
    }, ventetid);
  }

  function filtrer() {
    var sok = normaliser(felt.value);
    if (!sok) {
      if (lagret) {
        nav.querySelectorAll("[data-navsok]").forEach(function (li) {
          li.hidden = false;
        });
        alleDetails.forEach(function (details, i) {
          details.open = lagret[i];
        });
        lagret = null;
      }
      settStatus("");
      return;
    }
    if (!lagret) {
      lagret = alleDetails.map(function (details) {
        return details.open;
      });
    }
    var treff = 0;
    emner.forEach(function (emne) {
      var emnetPasser = emne.navn.indexOf(sok) !== -1;
      if (emnetPasser) treff++;
      var notatPasser = false;
      emne.notater.forEach(function (notat) {
        var passer = notat.navn.indexOf(sok) !== -1;
        if (passer) {
          treff++;
          notatPasser = true;
        }
        notat.li.hidden = !(emnetPasser || passer);
        if (notat.details) notat.details.open = passer;
      });
      emne.li.hidden = !(emnetPasser || notatPasser);
      if (emne.details) emne.details.open = emnetPasser || notatPasser;
    });
    settStatus(treff ? treff + " treff" : "Ingen treff");
  }

  felt.addEventListener("input", filtrer);
  felt.addEventListener("keydown", function (hendelse) {
    if (hendelse.key !== "Escape" || !felt.value) return;
    hendelse.preventDefault();
    felt.value = "";
    filtrer();
  });
  boks.hidden = false;
  // Nettleseren kan fylle inn feltet igjen når man går tilbake til siden.
  if (felt.value) filtrer();
})();
