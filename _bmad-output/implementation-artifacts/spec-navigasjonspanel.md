---
title: 'Navigasjonspanel med emner, notater og quizer'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '3ceef2af7981998d01529e8ccfda16c54317d9a7'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Innholdet står i en smal kolonne midt på siden, og på PC er det mye ledig plass til venstre. For å komme til et notat i et annet emne må man innom Oversikt og emnesiden (tilbakemelding fra Magnus 3.12).

**Approach:** På brede skjermer får alle sider for innloggede brukere et panel til venstre med emnene. Under hvert emne står notatene, og under hvert notat quizene. Emner og notater kan åpnes og lukkes, og panelet gjør det mulig å hoppe rett til et notat i et annet emne. Menyknappen i toppfeltet er uendret.

## Boundaries & Constraints

**Always:**
- **Struktur:**
  - Panelet er en `<nav aria-label="Emner og notater">`.
  - Emner og notater er `<details>`/`<summary>`, så de kan åpnes og lukkes uten JavaScript (AD-13).
  - Emnenavnet og notatnavnet er lenker til S4 og S7.
  - En quiz vises som «Lett, 10 spørsmål», samme tekst som på S7, og lenker til quizkortet (`/notater/<id>/#quiz-<pk>`).
- **Hva som er åpent:**
  - Emnet og notatet man står i, er åpne og markert.
  - Lenken til siden man står på (S4 eller S7), har `aria-current="page"`. Et emne eller notat man står under, men ikke på, har `aria-current="location"`. Endret av Magnus 3.12 etter review.
  - Det man står i, avgjøres fra URL-en (`request.resolver_match`). Gjelder siden en økt eller en jobb, brukes omfanget (AD-6).
  - Alt annet er lukket.
- **Data:**
  - Bare brukerens egne data, hentet med `egne` (AD-8).
  - Et fast antall spørringer, uansett hvor mange emner det er.
  - Dataene hentes bare når panelet faktisk vises (lat context processor).
- **Visning:**
  - Panelet vises fra `lg` (1024 px). Under det er det skjult, og innholdet er som i dag.
  - Det vises ikke for utloggede, på S1b eller på S15 uten innlogging.
  - Innholdet beholder bredden `max-w-3xl`.
- **UU og tester:** Skjermlesere og tastatur kan bruke panelet, og «Hopp til innhold» er fortsatt første fokus. Fargene er tokens fra DESIGN.md. axe-testene (`--tag nettleser`) og hele testsuiten er grønne.

**Never:**
- Ingen hamburgermeny.
- Ingen endring av menyknappen.
- Ingen JavaScript-lagring av hva som er åpent.
- Panelet vises ikke på mobil.
- Ingen nye URL-er eller modeller.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Notatside | Bruker på S7 for notat N i emne E, bredde 1366 | Panelet viser alle emnene, E og N er åpne og markert, og N viser quizene | N/A |
| Hoppe | Klikk på et notat i et lukket emne | S7 for det notatet, og det emnet er nå åpent | N/A |
| Oversikt | Bruker på S3 | Panelet viser alle emnene lukket | N/A |
| Ingen emner | Ny bruker | Panelet viser «Ingen emner ennå» og en lenke til Nytt emne | N/A |
| Økt eller jobb | S9–S12 eller S8 | Omfanget avgjør hva som er åpent: emnet (og notatet når det finnes) | N/A |
| Smal skjerm | Bredde 390 eller 320 | Panelet er skjult, og det er ingen sidelengs rulling | N/A |
| Andres data | En annen bruker har emner | De vises aldri | `egne` |
| Utlogget | S1, S2 | Ikke noe panel, og ingen spørringer for panelet | N/A |

</frozen-after-approval>

## Code Map

- `templates/base.html` -- `main` og brødsmulene er `max-w-3xl` og sentrert. Panelet og innholdet legges i et rutenett fra `lg`. Toppfeltet, testmodus-stripen og bunnteksten beholder full bredde.
- `farequiz/context_processors.py` og `settings.py` (TEMPLATES) -- ny lat context processor ved siden av `testmodus`.
- `studier/tilgang.py` -- `egne(modell, bruker)`.
- `studier/services/okter.py` -- `okt_omfang(okt)` gir omfanget (notat eller emne) til en økt, og brukes for S9–S12. En jobb har alltid `notat`.
- `templates/studier/notat.html` l. 67 -- `<h3 id="quiz-{{ quiz.pk }}">` er ankeret, og teksten er `get_vanskelighetsgrad_display`, `antall_sporsmal`.
- `studier/urls.py` -- URL-navnene (`emne`, `notat`, `last_opp`, `slett_emne`, `endre_navn`, `ov_pa_feil`, `jobb`, `sporsmal`, `lever`, `resultat`, `meld`).
- `templates/partials/topbar.html`, `static/js/meny.js` -- skal ikke endres.
- `static/css/input.css` -> `sh scripts/bygg-css.sh` -- nye Tailwind-klasser krever at CSS-en bygges på nytt, og `app.css` committes.
- Testene -- mange tester teller lenker eller bruker `html.index("/notater/")`. Panelet legger slike lenker tidlig på siden, så slike tester må avgrenses til `main`.
- `farequiz/tests_axe.py`, `farequiz/tests_designbilder.py` -- nettlesertestene (Chromium er installert).

## Tasks & Acceptance

**Execution:**
- [x] `farequiz/context_processors.py`, `farequiz/settings.py` -- lat `navigasjon` med emner, notater, quizer og aktivt emne og notat -- fast antall spørringer
- [x] `templates/partials/navigasjon.html` -- panelet etter reglene over
- [x] `templates/base.html` -- rutenett fra `lg`, og panelet bare for innloggede som har godtatt vilkårene
- [x] `static/css/input.css`, `static/css/app.css` -- eventuelle klasser, og CSS-en bygges på nytt
- [x] `studier/tests/test_navigasjon.py` -- radene i matrisen som kan testes på serversiden, og antall spørringer
- [x] Eksisterende tester -- avgrens til `main` der panelet gir falske treff
- [x] `EXPERIENCE.md` (informasjonsarkitektur og UU-tabellen), `DESIGN.md` (komponent) -- beskriv panelet

**Acceptance Criteria:**
- Given 1366 px, when en innlogget bruker åpner en side, then står panelet til venstre og innholdet like bredt som før.
- Given full testsuite og `--tag nettleser`, when de kjøres, then er alt grønt.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK (axe uten brudd)
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- **Lenken står foran `<details>`, ikke i `<summary>`.** Med lenken inne i `<summary>` ga axe `nested-interactive` (serious) på alle sider med panelet. Nå er raden `<li class="navpanel-punkt">` med lenken først og så `<details>`. `<summary>` har pilen, teksten «Notater i …» / «Quizer i …» for skjermleser og en usynlig kopi av navnet (samme klasser), så raden blir like høy som lenken også når navnet brytes. Lenken legges over raden med `position: absolute`. Tab-rekkefølgen er lenke, pil, innhold.
- **Spørringer:** tre (emner, notater, quizer med `Count("sporsmal")`), og én til på S8–S12 for å finne omfanget (`okt_omfang` med `select_related`, eller `notat__emne_id` for jobben). Notatsidene finner emnet fra treet uten egen spørring.
- **Etter review:** `aria-current` (`page` bare på S4- eller S7-lenken til siden man står på, ellers `location`) regnes ut i context processoren som `emne.aria_current` og `notat.aria_current`. Pilen er en `<span aria-hidden="true">▸</span>` som dreies, ikke generert innhold. `html` har `scroll-padding-top: 4rem`. Bunnteksten står i innholdskolonnen. S3 sorterer også på `pk` når navnene er like.
- **`vis_navigasjon`** settes av context processoren: innlogget, `vilkar_godtatt` satt og ikke `kontoer:vilkar`. `navigasjon` er en `SimpleLazyObject`.
- **Panelet er `sticky`** fra `lg` (`top: 4rem`, egen rulling ved behov). Klassene står i `input.css` i stedet for arbitrære Tailwind-verdier.
- **CSS-bygget** ble kjørt med `@tailwindcss/cli@4.3.5` fra npx-cachen. `app.css` fikk i tillegg `.shrink` fra skanningen av repoet, som er ufarlig.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (13 funn), Edge Case Hunter (4) og Verification Gap (4).

- **BH2 og EC3, `aria-current="page"` på lenker som ikke er gjeldende side:** medium, intent_gap. Regelen sto i den frosne delen. Magnus endret den 3.12: `page` bare på S4/S7-lenken til siden man står på, ellers `location`. Patchet uten tilbakerulling, fordi endringen er én attributtverdi.
- **BH1, diffen mangler `app.css` og specen:** false. De var bevisst utelatt fra review-diffen. Panelet vises ved 1366 px i skjermbildene, så `lg:block` er bygget.
- **BH3 og EC2, quizankeret havner under det sticky toppfeltet:** medium, patch (`scroll-padding-top`).
- **BH4, bunnteksten står ikke på linje med innholdet fra `lg`:** medium, patch.
- **BH5, hover og fokusrekkefølge i raden:** low, patch for hover. Fokusrekkefølgen (navnet før pilen) er avvist. Lenken er hovedhandlingen og bør komme først.
- **BH6, magisk tall for sticky-offset:** low, avvist. Panelet vises bare fra 1024 CSS-px, der toppfeltet ikke brytes.
- **BH7 og VG3, kartet over URL-navn er ikke testet for 8 sider:** medium, patch (subTest-løkke).
- **BH8 og VG4, utelukkelsen av S1b og vilkårene er ikke testet hver for seg:** low, patch (test på `/personvern/` for en bruker som ikke har godtatt).
- **BH9, sortering av notater og quizer og S14:** low, avvist. En fremmed pk på S14 finnes ikke i brukerens tre, så ingenting åpnes.
- **BH10, S3 sorterer uten `pk`:** low, patch.
- **BH11, docstringen til `Navigasjon`:** low, patch.
- **BH12, DESIGN.md og koden er ulike** (skygge, radhøyde, «Emner»): low, patch i DESIGN.md.
- **BH13, skjøre testmønstre:** low, avvist. De er lokale for panelet og retter seg etter malen.
- **VG1 og VG2, rekkefølgetestene på S4 og S7 måler panelet i stedet for `main`:** medium, patch (testene avgrenses til `main`).
- **EC1, treet vokser uten grense:** low, avvist. En student har få emner, og tre spørringer uansett.
- **EC4, `content: "▸" / ""` uten støtte for alt-tekst:** low, patch (`span aria-hidden`).
