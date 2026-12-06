---
title: 'Slette en enkelt quiz'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: 'c9b36897ea4640628c0f110ab33ff2b197726a6c'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** I dag kan man bare slette et helt notat (FR-10) eller emne (FR-6). En quiz man ikke vil ha, for eksempel en med dårlige spørsmål eller feil nivå, blir stående. PRD-en har «sletting av en enkelt quiz» som videre arbeid. Magnus har godkjent at den tas inn nå.

**Approach:** Hvert quizkort på S7 får en liten lenke «Slett quiz». Den går til en bekreftelsesside (S13c), som S13b. Siden sier hva som slettes: quizen, spørsmålene, forsøkene og historikken, og feilbankradene for spørsmålene. Etter slettingen kommer man til S7, som viser «Quizen «Lett, 10 spørsmål» er slettet.» én gang. Notatet, de andre quizene og dekningsgraden for spørsmålene deres påvirkes ikke.

## Boundaries & Constraints

**Always:**
- **Tjenesten:** `slett_quiz(quiz)` i `studier/services/sletting.py` gjør slettingen i én `transaction.atomic` (AD-1, AD-14). Kildesjekken tillater fortsatt bare `emner.py` og `sletting.py`.
- **Øvinger:** Spørsmålene fra quizen fjernes fra `Okt.innhold` i øvingene for notatet og for hele emnet. Det gjøres med samme funksjon som `slett_notat` bruker, gjort generell. En levert økt får `poengsum` og `antall` på nytt fra svarene som er igjen. En økt som blir tom, slettes.
- **Forsøkene** på quizen slettes med cascade, sammen med spørsmålene, svarene og feilbankradene.
- **Tilgang og bekreftelse:** Quizen hentes med `hent_egen` (404 for andres quiz). Sletting skjer bare med POST. GET viser bekreftelsen, og «Avbryt» kommer før «Slett» (NFR-8). Meldingen vises med Django messages og `partials/meldinger.html`.
- **Lenken på kortet** følger UI-løkka (rød kant og rød tekst på lys bakgrunn), men er liten. Den er ikke en fylt rød knapp.
- **Dokumentene:** PRD, arkitektur og EXPERIENCE.md oppdateres i samme endring.

**Never:**
- Ingen popup og ingen angring.
- Ingen endring av hva `slett_notat` og `slett_emne` sletter.
- Notatet, fila og de andre quizene røres ikke.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Slette | POST på egen quiz A med levert og påbegynt forsøk og feilbankrader | A, spørsmålene, forsøkene, svarene og feilbankradene er borte. Man sendes til S7 med meldingen én gang. Notatet og fila står | N/A |
| Andre quizer | Notatet har A og B, og et annet notat har C | B og C, med forsøk, feilbank og dekningsgrad for spørsmålene, er uendret. Notatets dekningsgrad regnes bare av B | N/A |
| Påbegynt øving | Øving for notatet eller emnet med spørsmål fra A og B | Bare B er igjen, og økten kan fortsettes og leveres | N/A |
| Levert øving | Levert øving for notatet eller emnet med A og B | Resultatsiden viser bare B-radene, med poengsum fra dem, og gir ikke 500 | N/A |
| Øving med bare A | Øvingen inneholder bare spørsmål fra A | Økten slettes | N/A |
| Generering | En ny quiz lages for notatet mens A slettes, eller en gammel S8-fane spør etter A sin jobb | Den aktive jobben røres ikke. Den gamle fanen sendes til S7 og gir ikke 500 | N/A |
| Andres quiz | GET eller POST på en annen brukers quiz | 404, ingenting slettes | `hent_egen` |
| GET | Bekreftelsessiden | Siden sier hva som slettes, og ingenting slettes | N/A |

</frozen-after-approval>

## Code Map

- `studier/services/sletting.py` -- `slett_notat` og `_fjern_fra_emneovinger` er mønsteret. `slett_quiz` legges her.
- `studier/models.py` -- `Okt.quiz` (CASCADE, bare forsøk), `Okt.notat` (null ved emneøving) og `Okt.innhold`. `Quiz.jobb` er OneToOne fra quizen til jobben, så jobben slettes ikke med quizen.
- `studier/views.py` -- `slett_notat` er mønsteret. `_vis_notat` lager quizkortene. `steg` leser `objekt.quiz` for en ferdig jobb og må tåle at quizen er slettet.
- `studier/urls.py` -- `quizer/<int:pk>/slett/`, name `slett_quiz`.
- `templates/studier/slett_notat.html` -- malen for S13b. `slett_quiz.html` følger den.
- `templates/studier/notat.html` -- quizkortet med «Ta quiz».
- `studier/tests/test_slett_notat.py` -- mønsteret for testene. `test_flere_quizer.py` sjekker i dag at quizen ikke kan slettes.
- `studier/tests/test_tilgang_urler.py` -- nye URL-er må ha et oppsett.
- `farequiz/tests_axe.py` -- S13b-testen er mønsteret.
- `prd.md`, `ARCHITECTURE-SPINE.md` (+ `.memlog.md`), `EXPERIENCE.md`.

## Tasks & Acceptance

**Execution:**
- [x] `studier/services/sletting.py` -- `slett_quiz`, og `_fjern_fra_emneovinger` gjort generell for et utvalg økter -- AD-14, AD-16
- [x] `studier/views.py`, `studier/urls.py`, `templates/studier/slett_quiz.html` -- S13c med brødsmuler «Oversikt › emne › notat › Slett quiz» og tilbake til notatet. `steg` tåler en ferdig jobb uten quiz
- [x] `templates/studier/notat.html` -- «Slett quiz» på hvert kort, etter «Ta quiz»
- [x] `studier/tests/test_slett_quiz.py` -- alle radene i matrisen, tilgang, lenken på kortet
- [x] `studier/tests/test_flere_quizer.py`, `test_tilgang_urler.py`, `farequiz/tests_axe.py` -- oppdater, ny URL, axe for S13c og S7 etter sletting
- [x] `prd.md` -- ny FR-34, endre FR-6, FR-10 og FR-16, fjern fra videre arbeid
- [x] `ARCHITECTURE-SPINE.md` -- AD-1, AD-3, AD-14, AD-16 og URL-ene. Memlog-linje
- [x] `EXPERIENCE.md` -- S13c, S7-raden, sletting og UU-tabellen

**Acceptance Criteria:**
- Given et notat med to quizer, when brukeren trykker «Slett quiz» på det ene kortet og bekrefter, then står bare det andre kortet igjen på S7, og meldingen har fokus.
- Given full testsuite, when `manage.py test`, axe-testene og ruff kjøres, then er alt grønt.

## Design Notes

Jobben blir stående: den er historikk for genereringen, og S8b viser «Quizen er klar» for den. Men `raatt_svar` tømmes, fordi den har hele teksten til quizen. Ellers ville teksten bli liggende etter at brukeren har slettet quizen.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- Implementert av en underagent. 771 tester OK, nettlesertestene 55 OK (1 hoppet over fra før: designbildene uten `DESIGNBILDER`), ruff grønn. CSS-en trengte ikke å bygges på nytt: alle klassene fantes i `app.css`.
- `_fjern_fra_emneovinger(emne_id, …)` heter nå `_fjern_fra_ovinger(okter, …)` og tar et utvalg økter. `slett_notat` sender emneøvingene, `slett_quiz` sender øvingene for notatet og for emnet. Forsøk blir aldri med (filteret på `type=oving` ligger i funksjonen).
- Jobben slettes ikke, se Design Notes. `steg` henter quizen med `Quiz.objects.filter(jobb=…)` og gir `HX-Redirect` til S7 når den er slettet. Før ville en gammel S8-fane gitt 500. `/jobber/<id>/` for en ferdig jobb sendte alt til S7.
- S13c sier antall spørsmål og viser datoen quizen ble laget. Teksten følger dataene: historikken bare med leverte forsøk, et påbegynt forsøk når det finnes, og feilbanken og «Øv på feil» bare når et spørsmål har en åpen feilbankrad eller står i en øving.
- Lenken på kortet: `text-sm`, `px-3`, `min-h-11`, 2px rød kant, og en skjult tekst med quizen («Slett quiz Lett, 10 spørsmål»). Den står i samme rad som «Ta quiz», og under den på mobil.
- Utenfor oppgavelista: navigasjonspanelet markerer notatet på S13c, som på S13b (`_QUIZSIDER` i `context_processors.py`, test i `test_navigasjon.py`). DESIGN.md (UI-løkka, sletting) og `epics-christian.md` (FR-16, FR-34) er oppdatert. Kommentarene i `models.py` og kildesjekken nevner `slett_quiz`. `test_generering` sjekket at «Ta quiz» var eneste lenke til quizene.
- Ny FR-34 i PRD-en (høyeste FR var 33). FR-16 sa også at en quiz ikke kan slettes, og er endret.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (13 funn), Edge Case Hunter (3) og Verification Gap (0 hull).

- **BH1, like quiznavn** (lenke for skjermleser og melding, WCAG 2.4.4): medium, patch (datoen tas med).
- **BH2, påbegynt forsøk nevnes ikke på S13c:** low, patch.
- **BH3, teksten på S13c følger ikke dataene:** low, patch.
- **BH4, dobbel innsending gir 404:** low, avvist. Quizen og S7-målet er ikke lenger knyttet sammen, og 404 sier det som er sant.
- **BH5 og EC1–EC3, kappløp ved samtidige forespørsler:** low, avvist. Samme vurdering som for slette-notat: vinduet er én POST, og et svar fra en gammel side gir `SvarAvvist`.
- **BH6, gammel S8-fane uten melding:** low, patch.
- **BH7, ZIP-sidene etter sletting av quiz er ikke testet:** low, patch.
- **BH8 og BH9, sporbarhet for FR-34 og motsigelsen i FR-16:** low, patch.
- **BH10, specen mangler i diffen:** false. Den er utelatt bevisst.
- **BH11, HEAD og aggregatene på S4:** low, avvist. Dekningsgraden regnes ut (AD-4) og dekkes av `test_dekningsgrad_emne`.
- **BH12, eierskap i panelet for `_QUIZSIDER`:** low, patch.
- **BH13, layout og rekkefølge på kortet:** low, avvist. «Ta quiz» står først i DOM-en, og høyden er 44 px.
- Etter review (koordinatoren): datoen står i den skjulte teksten på lenken og i meldingen («Quizen «Lett, 10 spørsmål» fra 3. desember 2026 er slettet.»), så to like quizer kan skilles (2.4.4). En gammel S8-fane får `messages.info` «Quizen er slettet.» før `HX-Redirect`. Nye tester: S8b og `/zip/<id>/steg/` etter sletting av en quiz fra en ZIP, og navigasjonspanelet for en annens og en slettet quiz. `epics-christian.md`: FR-34 i kravdekningen, Epic 7 og «Bør», og FR-16 og akseptansekriteriet er skrevet om.
