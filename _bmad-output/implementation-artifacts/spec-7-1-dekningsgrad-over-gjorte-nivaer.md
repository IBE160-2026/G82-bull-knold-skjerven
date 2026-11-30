---
title: 'Story 7.1: Dekningsgrad over gjorte nivåer'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
baseline_commit: '2936f5991e3b5d081cebfc371c0ab6ecbea6e5e0'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Dekningsgraden teller nivåer studenten ikke har gjort, som 0 %. Lett 0 %, middels 20 % og ingen quiz på vanskelig gir derfor 6 %, og uten vanskelig kommer man aldri over 50 % (MAG-12). Gruppa avgjorde i D3 at bare det man har gjort, skal telle (FR-24, FR-25, AD-4, story 7.1 i epics).

**Approach:** `services.dekningsgrad` regner et nivå som gjort når minst ett ikke-meldt spørsmål på nivået har et svar i en levert økt. Totalen blir det vektede snittet av de gjorte nivåene, eller `None` når ingen er gjort, og snittet for emnet hopper over notater uten dekningsgrad. S7 viser «Ikke tatt ennå» for et nivå med quiz som ikke er gjort, og «Ingen dekningsgrad» når ingenting er gjort. S4 viser «Ingen dekningsgrad» på notatkortet i samme tilfelle. Hjelpeteksten på S7 får ny ordlyd uten 50 %-setningen. Testene skal dekke regneeksemplene 12 %, 70 % og 100 % og at en ny quiz bare senker tallet på et gjort nivå.

</frozen-after-approval>

## Implementation Notes

- `studier/services/dekningsgrad.py`: `Dekning.total` er `float | None`, og `Dekning.gjorte` (frozenset) er nytt. «Gjort» regnes i den samme aggregeringen som før (`besvart` = Exists(levert Svar) talt per notat og nivå), så antall spørringer er uendret (2 per notatliste, 3 for emner). `snitt` hopper over notater med `total is None`. `har_quiz` er beholdt, fordi S4 skiller «Ingen quiz» fra «Ingen dekningsgrad».
- `studier/views.py` (`_dekning`): hvert nivå får `gjort`.
- `templates/studier/notat.html`: «Ingen dekningsgrad» uten reiserute når `total` er `None`, «Ikke tatt ennå» for et nivå med quiz som ikke er gjort, og ny hjelpetekst. «Vanskelige spørsmål teller mest (50 %)» er beholdt, fordi vektene er de samme for nivåene som teller.
- `templates/studier/emne.html`: notatkortet viser «Ingen dekningsgrad» når notatet har quiz, men ingen gjorte nivåer.
- Testene: regneeksemplene 12 %, 70 % og 100 %, en ny quiz på et gjort mot et ikke-gjort nivå, og at et notat som ikke er tatt, hoppes over i snittet for emnet. `_fr25` i testene for S4 er endret, så notat B fortsatt gir 40 % med alle nivåene gjort. 602 tester OK.
- Beslutning: et nivå uten quiz viser fortsatt «Ingen quiz», og «Ikke tatt ennå» gjelder bare nivåer som har quiz. Det skiller «lag en quiz» fra «ta quizen».

## Review Triage Log

- Blind Hunter-underagenten ble ikke startet. Brukeren har ikke bedt om underagenter i denne økta, så reviewen ble gjort her mot diffen.
- Sjekket: alle steder som leser `Dekning.total` (bare `_dekning`, `snitt` og malene for S4/S7) tåler `None`. Ingen funn.
- Sjekket: `gjorte` bruker bare ikke-meldte spørsmål (samme `ikke_meldt()`-utvalg), så et nivå der alt er meldt, verken har quiz eller er gjort. Ingen funn.
- low (avvist): kommentaren i `emne.html` har lange linjer. Kosmetisk.

