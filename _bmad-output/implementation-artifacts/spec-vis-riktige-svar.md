---
title: 'Vis riktige svar på resultatsiden'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: '942d1c7c27baa3110896e5991271660a0a87449c'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Resultatsidene (S11 etter en quiz og S12-resultatet etter «Øv på feil») viser riktig svar og begrunnelse bare for spørsmål som er lært (AD-20, `fasit_synlig`). Det holder feilbanken nyttig, men en student som står fast, har ingen måte å se hva som var riktig.

**Approach:** Resultatsiden får en lukket boks «Vis riktige svar» (`<details>`/`<summary>`). Når studenten åpner den, ser hen riktig svar og begrunnelse for hvert spørsmål som ble besvart feil i økten. Boksen er lukket når siden åpnes. Lærte spørsmål viser fasiten som før. Magnus har godkjent dette.

## Boundaries & Constraints

**Always:**
- **Bare resultatsidene.** Fasiten sendes fortsatt aldri til spørsmålssidene på S9 og S12 eller til S10 (AD-20). Viewet `resultat` er det eneste som lager den nye lista.
- **Skjult til studenten åpner.** Fasiten for feil svar står bare inne i `<details>` uten `open`. Den står ikke i radene, i attributter eller andre steder på siden. Lukket `<details>` er skjult både på skjermen og for skjermlesere, og virker uten JavaScript (AD-13).
- **Bare lesing.** Å åpne boksen sender ingen forespørsel og endrer ikke feilbanken, `riktige_pa_rad`, poengsummen eller dekningsgraden.
- **Meldte spørsmål (FR-31):** En ✕-rad som er meldt, kommer med i boksen, merket «Du har meldt spørsmålet som feil eller uklart, så fasiten kan være feil.» Spørsmålet er alt ute av feilbanken, så fasiten koster ikke noe for læringen, og studenten får se hva appen mente var riktig. Utenfor boksen vises fortsatt ingen fasit for et meldt spørsmål.
- **Samme mal for S11 og S12.** `lang` settes på spørsmål, svar og begrunnelse når quizen ikke er på norsk.
- **Dokumentene:** PRD, AD-20 (med memlog-linje), EXPERIENCE.md og DESIGN.md oppdateres i samme endring.

**Never:**
- Ingen JavaScript, ingen ny URL og ingen lagring av at boksen er åpnet.
- Boksen er aldri åpen fra start, og fasiten for feil svar står aldri utenfor den.
- Ingen endring i hva «lært» betyr, eller i Lært-seksjonen på S12.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| S11 med feil | Levert forsøk, 2 av 5 riktige | Boksen «Vis riktige svar» er lukket og har de tre ✕-spørsmålene med riktig svar og begrunnelse. Fasiten står ikke utenfor boksen | N/A |
| Alt riktig | Levert forsøk eller øving uten feil | Ingen boks | N/A |
| S12 med feil | Levert øving med ett ✕-svar og ett som ble lært | ✕-spørsmålet står i boksen. Det lærte står i Lært-seksjonen som før og ikke i boksen | N/A |
| Lært senere | ✕-rad i et gammelt forsøk der spørsmålet nå er lært | Fasiten står i raden som før, og spørsmålet står ikke i boksen | N/A |
| Meldt | ✕-rad som er meldt som feil | Spørsmålet står i boksen med merknaden om at fasiten kan være feil. Raden viser «Meldt som feil» uten fasit | N/A |
| Ingen endring | Resultatsiden hentes flere ganger | Feilbankradene, poengsummen og dekningsgraden er uendret | N/A |
| Spørsmålssidene | S9 og S12 for et spørsmål som står i boksen på et resultat | Ingen `er_riktig`, begrunnelse eller riktig svar i HTML eller kontekst | AD-20 |
| Språk | Quiz med `sprak="en"` | Spørsmål, riktig svar og begrunnelse i boksen har `lang="en"` | N/A |

</frozen-after-approval>

## Code Map

- `studier/views.py` -- `resultat` lager radene og bestemmer fasit med `fasit_synlig`. Her lages lista for boksen.
- `studier/services/feilbank.py` -- `fasit_synlig` (lært = fasit). Endres ikke.
- `templates/studier/resultat.html` -- S11 og S12-resultatet. Boksen står etter svarlista.
- `static/css/input.css` -- `.meny` og `.navpanel-pil` er mønsteret for å skjule markøren og dreie pilen.
- `studier/tests/test_levering.py`, `test_melde.py`, `test_oving_resultat.py` -- AD-20-testene for resultatsiden, som i dag sier at fasiten ikke står på siden i det hele tatt.
- `studier/tests/test_okter.py`, `test_oving.py` -- AD-20 for spørsmålssidene. Skal være grønne uendret.
- `farequiz/tests_axe.py` -- `test_s11_resultat` og `_levert_med_feil` er mønsteret.
- `prd.md`, `ARCHITECTURE-SPINE.md` (+ `.memlog.md`), `EXPERIENCE.md`, `DESIGN.md`.

## Tasks & Acceptance

**Execution:**
- [x] `studier/views.py` -- `resultat` gir `skjult_fasit`: én post per ✕-rad uten fasit i raden, med nummer, tekst, `lang`, fasit og `meldt`. Alternativene hentes med `prefetch_related`, så antall spørringer ikke vokser -- AD-20
- [x] `templates/studier/resultat.html`, `static/css/input.css` (+ bygget `app.css`) -- `<details class="fasitboks">` med «Vis riktige svar» etter svarlista -- AD-13
- [x] `studier/tests/test_vis_riktige_svar.py` -- alle radene i matrisen
- [x] `studier/tests/test_levering.py`, `test_melde.py`, `test_oving_resultat.py` -- testene som sa «ingen fasit på siden», sier nå «ingen fasit utenfor den lukkede boksen»
- [x] `farequiz/tests_axe.py` -- axe med boksen åpen på S11, også på 320 px
- [x] `prd.md` -- ny FR-35, og FR-19, FR-23, FR-31 og 4.5 endres
- [x] `ARCHITECTURE-SPINE.md` -- AD-20 og testkonvensjonen. Memlog-linje
- [x] `EXPERIENCE.md`, `DESIGN.md` -- S11/S12, Resultatliste/Resultatrad, UU-tabellen, ny komponent

**Acceptance Criteria:**
- Given et levert forsøk med feil, when studenten tabber til «Vis riktige svar» og trykker Enter, then åpnes boksen med fasit og begrunnelse, og skjermleseren sier at den er utvidet.
- Given full testsuite, when `manage.py test`, axe-testene og ruff kjøres, then er alt grønt.

## Design Notes

Én boks for hele økten, ikke én per rad: det er én bevisst handling, og radene blir som før. Boksen ligger etter svarlista og før knappene, så den ikke kommer foran resultatet i leserekkefølgen. Chrome kan åpne en lukket `<details>` når man søker med Ctrl+F. Det er greit: studenten har da selv lett etter svaret.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- Implementert av en underagent. CSS-en er bygget på nytt (`.fasitboks` i `input.css`).
- `resultat` henter alternativene med `prefetch_related("sporsmal__alternativer")` og finner det riktige i Python. `.get(er_riktig=True)` per lærte rad er borte, så antall spørringer per spørsmål er det samme som før (`test_sporringer_vokser_ikke_utover_fasit_synlig` er uendret og grønn).
- `skjult_fasit` får en ✕-rad der raden ikke alt har fasit. Et riktig svar kommer aldri med, så den lærte og meldte ✓-raden i en øving står verken i Lært eller i boksen (FR-31 som før).
- Meldte spørsmål: med i boksen, med merknaden «Du har meldt spørsmålet som feil eller uklart, så fasiten kan være feil.» Raden viser fortsatt «Meldt som feil» uten fasit. FR-31 er endret tilsvarende.
- Ny hjelper `del_fasitboks(html)` i `studier/tests/fabrikk.py`: deler siden i resten og boksen, og feiler hvis det er mer enn én boks eller den er `open`. Endret med vilje, fordi de sa at fasiten ikke står på siden i det hele tatt: `test_levering.test_fasit_skjult_for_feil_svar`, `test_melde.test_fasit_vises_ikke_etter_melding` og `test_laert_for_melding_viser_ikke_fasit`, `test_oving_resultat.test_feil_svar`, `test_ingen_fasit_for_ikke_laerte` og `test_riktig_alternativ_for_andre_star_ikke_pa_siden`. Nå sier de at fasiten bare står i den lukkede boksen. AD-20-testene for spørsmålssidene (`test_okter`, `test_oving`) er uendret.
- Nye tester: `studier/tests/test_vis_riktige_svar.py` (8, én per rad i matrisen). Axe: `test_s11_resultat_riktige_svar_apne` og `test_mobil_s11_resultat_riktige_svar_apne`. Begge åpner boksen med Enter og sjekker først at innholdet er skjult. Mobiltesten sjekker også at siden ikke ruller sidelengs.
- PRD: ny FR-35 i 4.5, og FR-19, FR-23, FR-31 og beskrivelsen av 4.5 er endret. Utenfor oppgavelista: `epics-christian.md` (FR-35 i kravlista, «Bør», Epic 3 og FR-19). UJ-1 er ikke endret, fordi den fortsatt stemmer når boksen ikke åpnes.
- UX: Dokumentene i `ux-G82-…-2026-11-11` er oppdatert, de samme som ble endret for FR-34. Kopien i `ux-G82-…-2026-11-15-christian` er ikke endret.
- Etter review (koordinatoren):
  - Et spørsmål som er både lært og meldt og besvart feil, står i boksen med merknaden, fordi raden ikke har fasit (FR-31). Det står i FR-35 og AD-20 og har en egen test (`test_meldt_og_laert`).
  - Teksten viser antallet («Vis riktige svar (3)»), og hvert kort har «Ditt svar».
  - `resultat` lager fasit bare for rader som trenger den (synlig eller feil svar), med `next(..., None)` som vern.
  - `del_fasitboks` finner boksen også når `open` eller et annet attributt står etter `class`, og sjekker `open` på selve taggen. Testen for rekkefølgen leter etter `</details>` fra boksens start.
  - Axe: S12-resultatet med boksen åpen, og et tilfelle med mellomrom. Hjelperen sjekker at `open` slås på, av og på igjen.
  - `epics-christian.md`: FR-19 i kravdekningen, Epic 3 (to steder) og Story 3.3 er skrevet om, og Story 3.3 har et nytt akseptansekriterium for FR-35. FR-19 i PRD-en heter nå «Se resultat med fasiten skjult».
- Verifisering (før review): `manage.py test` 783 OK, `--tag nettleser` 57 OK (1 hoppet over fra før), og ruff er grønn.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (9 funn), Edge Case Hunter (3) og Verification Gap (0 hull, 1 annet funn).

- **BH1 og EC2, rekkefølgesjekken finner menyens `</details>`:** low, patch.
- **BH2, EC3 og VG, regexen fanger ikke en boks med `open`:** low, patch.
- **BH3 og EC1, fasit bygges for hver rad, og `next` uten reserve:** EC1 «spørsmål uten riktig alternativ» er false, fordi AD-7 sikrer nøyaktig ett når quizen lagres. Å bygge fasiten bare der den trengs er low, patch.
- **BH4, ingen axe-test av S12 med åpen boks:** low, patch.
- **BH5, mellomromstasten og vekslingen av `open` er ikke testet:** low, patch.
- **BH6, meldt og lært samtidig:** low, patch (meldt går foran, dokumentert og testet).
- **BH7, Epic 3, Story 3.3 og overskriften på FR-19:** low, patch.
- **BH8, specen og `app.css` mangler i diffen:** false. De er utelatt bevisst og committes sammen.
- **BH9 og BH10, «Ditt svar» i kortene og antallet i oppsummeringen:** low, patch.
## Endret etter brukertest 6.5 (8.12.2026)

I brukertest 6.5 leste D1 «Vis riktige svar» som svarene D1 hadde riktig, men boksen viste fasiten for de feil svarene (funn F2 i `brukertest-6-5.md`). Christian bestemte at resultatsiden får to bokser:

- «Vis riktige svar (N)» viser spørsmålene som ble besvart riktig i økten, med svaret og begrunnelsen (`riktige_svar` i viewet `resultat`, `data-boks="riktige"`). Kortene har grønn kant.
- Fasiten for feil svar står i en egen boks, «Se fasit for feil svar (N)», under den første. Innholdet er det samme som i specen over (`skjult_fasit`, `data-boks="feil"`), også for meldte og for spørsmål som er både lært og meldt.
- En boks uten innhold vises ikke. Ingen av dem er åpne fra start.
- Testene: `del_riktigboks` i `fabrikk.py`, `RiktigeSvarTest` i `test_vis_riktige_svar.py`, og axe-testene åpner begge boksene.
- FR-19, FR-23, FR-31, FR-35, AD-20, `EXPERIENCE.md`, `DESIGN.md` og `epics-christian.md` er oppdatert. Intent-delen over er ikke endret, fordi den beskriver det Magnus godkjente 6.12, og det gjelder fortsatt for fasitboksen.
