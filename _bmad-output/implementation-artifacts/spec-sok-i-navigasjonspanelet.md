---
title: 'Søk i navigasjonspanelet'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: 'cdfa8ec985bbd24622f7630f6ab7788de17c3178'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** En student med mange emner og notater må åpne emne etter emne i navigasjonspanelet (`spec-navigasjonspanel.md`) for å finne et notat. Det tar tid.

**Approach:** Panelet får et lite søkefelt over emnelista. Mens studenten skriver, vises bare emnene, notatene og quizene som passer, og resten skjules.

**Beslutninger (godkjent av Magnus):**
- Filtreringen skjer i nettleseren mens man skriver, i et nytt lite skript (for eksempel `static/js/navsok.js`) som lastes med de andre skriptene i `templates/base.html`.
- Søket skiller ikke mellom store og små bokstaver eller aksenter, og å, æ og ø håndteres fornuftig. Det søker i emnenavn, notatnavn og quiztekstene.
- Et emne vises hvis emnet selv eller et av notatene eller quizene under det passer. Emner og notater som passer, åpnes (`<details open>`) mens man søker, og det som var åpent før, kommer tilbake når feltet tømmes.
- Når ingenting passer, står «Ingen treff».
- Progressiv forbedring (AD-13): Uten JavaScript vises ikke feltet. Det rendres med `hidden`, og skriptet viser det. Panelet virker da som i dag.
- Tilgjengelighet: synlig etikett (kan være kompakt), `type="search"`, en linje med `aria-live="polite"` som sier antall treff eller «Ingen treff», og Esc tømmer feltet. Innholdskolonnen flytter seg ikke. Bare tokens fra DESIGN.md.
- EXPERIENCE.md og DESIGN.md (komponenten for panelet) oppdateres i samme endring.

</frozen-after-approval>

## Implementation Notes

- **Malen:** `templates/partials/navigasjon.html` har feltet (`block w-full`) øverst i kortet, over «Emner», i en `<div class="navsok" data-navsok-boks hidden>`: `<label for="navsok">Søk i emner og notater</label>`, `<input id="navsok" type="search" autocomplete="off">` og `<p id="navsok-status" aria-live="polite">`. Feltet står bare der når brukeren har emner. Uten emner er det ingenting å søke i. Emner, notater og quizer har `data-navsok="emne|notat|quiz"` på `<li>`, så skriptet ikke er avhengig av klassene.
- **Skriptet:** Nytt `static/js/navsok.js`, lastet i `{% block skript %}` i `base.html` bare når `vis_navigasjon` er sann. Det viser feltet og filtrerer på `input`. Søket gjelder bare emnenavn og notatnavn. Quiztekstene («Lett, 10 spørsmål») søkes ikke i, for da ville «lett» eller «spørsmål» åpne alle notatene. Quizene vises under et notat som vises. Navnet hentes fra lenken i hver `<li>`. Søket normaliseres likt på begge sider: små bokstaver, æ → ae, ø → o, å → a, NFD uten kombinerende tegn (é → e), og så oe → o og aa → a. Da finner «ovelse», «oevelse» og «Øvelse» hverandre, og «Aarsregnskap» finner «årsregnskap». Et emne eller notat som passer, vises med alt under seg. Ellers vises bare det som passer. Emner og notater med treff åpnes. Hva som var åpent, lagres når søket begynner, og settes tilbake når feltet tømmes (Esc, krysset i feltet eller sletting). Det man åpner eller lukker selv under søket, forkastes da. Esc gjør bare noe når feltet har tekst. Statuslinja sier «N treff», der N er antall emne- og notatrader som selv passer, eller «Ingen treff». Filtreringen skjer med en gang, men statuslinja oppdateres 400 ms etter siste tastetrykk, så skjermleseren ikke leser opp hvert mellomtrinn. Skriptet filtrerer ved oppstart hvis nettleseren har fylt inn feltet igjen ved «tilbake».
- **CSS:** `.navsok`, `.navsok-status` og `.navsok-status:empty` i `static/css/input.css`, bare med tokens. De andre klassene fantes. `static/css/app.css` er bygget på nytt med Tailwind 4.3.5. Innholdskolonnen flytter seg ikke: panelet er en egen kolonne med `align-self: start`, og nettlesertesten sjekker at `main` står på samme sted før og etter filtrering.
- **Tester:** `SokTest` i `studier/tests/test_navigasjon.py`: feltet rendres med `hidden`, etikett, `type="search"` og `aria-live`, og står over emnelista; `data-navsok` finnes for emne, notat og quiz; ingen emner gir ikke noe felt; skriptet lastes med panelet, men ikke utlogget eller på S1b. Skript-URL-en i testen bygges med `static()`. I `farequiz/tests_axe.py`: `test_sok_i_navigasjonspanelet` (notatnavnet med store bokstaver viser bare emnet og notatet, åpnet, og «1 treff»; Esc gir alt tilbake og lukket; «-og-» gir «2 treff» for to av tre notater i samme emne; «okonomi og arsregnskap», «Oekonomi», «Aarsregnskap», «ovelse» og «laering» finner riktig emne; «lett» (quiztekst) gir «Ingen treff»; axe både med treff og uten), `test_sok_pa_s7_gir_tilbake_det_som_var_apent` (på S7 er emnet og notatet åpne; søk på et annet emne og Esc gir dem åpne igjen, med samme `aria-current`; axe) og `test_sokefeltet_vises_ikke_uten_javascript`.
- **Dokumenter:** EXPERIENCE.md (avsnittet om navigasjonspanelet og UU-raden for panelet) og DESIGN.md (komponenten «Navigasjonspanel»).
- **Verifisering:** `manage.py test` 789 OK. `manage.py test --tag nettleser` 61 OK (1 hoppet over: designbildene, som krever `DESIGNBILDER`). `ruff check` og `ruff format --check` grønne. Det var før rettelsene etter review. Etter dem er `studier.tests.test_navigasjon` (27 OK) og de tre søketestene i `tests_axe.py` (3 OK) kjørt, og `ruff` er grønn for de endrede testfilene.
- **Å merke seg:** Statuslinja er ikke testet med en ekte skjermleser. oe → o og aa → a gjelder alle ord, så noen få søk gir ekstra treff (for eksempel finner «png» også «poeng»).

## Review Triage Log

Blind Hunter, 13 funn:
- **Feltet er ikke i full bredde:** low, patch.
- **Quizer søkes, så «lett» treffer overalt:** medium, patch (bare emner og notater søkes).
- **«N treff» er ikke definert:** low, patch.
- **Usynlige tegn i regexen:** low, patch (`̀-ͯ`).
- **Gjenoppretting av det som var åpent, og æ og «ovelse», er ikke testet:** low, patch (test på S7).
- **«oe» og «aa» gir ikke treff:** low, patch.
- **`aria-live` ved hvert tastetrykk:** low, patch (400 ms forsinkelse på statuslinja).
- **`boks` mangler i sjekken før skriptet går videre:** low, patch.
- **«Emner» står to ganger i malen:** low, patch.
- **Endringer gjort under søket nullstilles:** low, patch (dokumentert).
- **Statisk URL i testen:** low, patch (`static()`).
- **Specen og `app.css` mangler i diffen:** false. De er utelatt bevisst.
