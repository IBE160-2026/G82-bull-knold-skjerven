---
title: 'Endre passord og slette konto'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: 'eee7702bc327dee19812b85c167c14cc086c6a17'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** En bruker kan ikke endre passordet sitt eller slette kontoen sin. Personvernerklæringen (S15) sier at man må ta kontakt med Ola Normann for å få kontoen slettet. PRD-en har «Konto: glemt passord, endring av passord og sletting av konto» under videre arbeid.

**Approach:** En ny kontoside S17 `/konto/` («Konto»), med lenke fra «Meny» i toppfeltet. Den viser e-posten, skjemaet «Endre passord» og en rød boks «Slett konto». Boksen går til bekreftelsessiden S18 `/konto/slett/`, der brukeren skriver passordet sitt. Da slettes alle emnene med alt innhold og filene, og så brukeren. Brukeren logges ut og kommer til S1 med «Kontoen er slettet.». Glemt passord er fortsatt videre arbeid.

## Boundaries & Constraints

**Always:**
- **Endre passord:** Djangos `PasswordChangeForm`: gammelt passord, nytt passord to ganger og passordreglene i `AUTH_PASSWORD_VALIDATORS` (minst 8 tegn, med teksten fra `feilmeldinger.py`). Bare POST, med CSRF. Brukeren blir innlogget (`update_session_auth_hash`), og S17 viser «Passordet er endret.» med `partials/meldinger.html`.
- **Skjemaet:** Som S2: skjemakort, felt med `<label>`, `autocomplete` (`current-password`, `new-password`), feil i rød ramme øverst som får fokus, og hvert felt koblet til feilen sin med `aria-describedby` og `aria-invalid`.
- **Slette konto:** Egen side, ingen popup. «Avbryt» kommer før «Slett» i tab-rekkefølgen. Siden sier nøyaktig hva som slettes: alle emner, notater med filer, quizer, historikk, sammendrag og ZIP-opplastinger. Brukeren må skrive passordet sitt. Bare POST sletter.
- **Tjenesten:** `services.sletting.slett_bruker(bruker)` sletter hvert emne med `slett_emne` og så brukeren, i én `transaction.atomic`. Filene slettes etter commit (AD-1, AD-14). Bare brukerens egne data røres.
- **Etterpå:** Brukeren logges ut og sendes til S1, som viser «Kontoen er slettet.» én gang.
- **S15:** Setningen om å ta kontakt med Ola Normann for sletting byttes med at kontoen kan slettes på kontosiden. Resten av teksten står.
- **Dokumentene:** PRD, arkitektur og EXPERIENCE.md oppdateres i samme endring. DESIGN.md bare hvis det trengs en ny komponent.

**Never:**
- Ikke glemt passord, ingen e-post og ingen endring av e-post.
- Ingen angring og ingen myk sletting.
- Ingen popup og ingen JavaScript som krav.
- Ingen endring av `slett_emne`, og ingen nye steder som kaller `.delete()` utenfor `emner.py` og `sletting.py`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Endre passord | POST med riktig gammelt passord og to like nye på minst 8 tegn | Passordet er byttet, brukeren er fortsatt innlogget, og S17 viser «Passordet er endret.» | N/A |
| Feil gammelt passord | POST med feil gammelt passord | Passordet er uendret, og S17 viser feilen ved feltet | Feil i ramme øverst med fokus, `aria-describedby` |
| Nye passord ulike | De to nye passordene er ulike | Passordet er uendret, feilen står ved det andre feltet | Som over |
| Svakt nytt passord | Nytt passord under 8 tegn | Passordet er uendret, «Passordet må ha minst 8 tegn.» | Som over |
| GET på passordendringen | GET `/konto/passord/` | 405, ingenting endres | `require_POST` |
| Slette konto | POST på S18 med riktig passord | Brukerens emner, notater, quizer, økter, svar, feilbank, sammendrag og ZIP-opplastinger er borte, filene slettes etter commit, brukeren er slettet og logget ut, og S1 viser «Kontoen er slettet.» | N/A |
| Feil passord ved sletting | POST på S18 med feil eller tomt passord | Ingenting slettes, og S18 viser feilen ved feltet | Feil med fokus, `aria-describedby` |
| En annen bruker | En annen bruker har emner og filer | Den andre brukerens rader og filer er uendret | N/A |
| Utlogget | GET eller POST på `/konto/`, `/konto/passord/` eller `/konto/slett/` | Sendes til innlogging med `next`, ingenting endres | `LoginRequiredMiddleware` |
| Uten CSRF | POST uten token | 403, ingenting endres | `CsrfViewMiddleware` |

</frozen-after-approval>

## Code Map

- `kontoer/views.py`, `kontoer/urls.py` -- nye views `konto` (S17, GET), `endre_passord` (POST) og `slett_konto` (S18, GET og POST).
- `kontoer/forms.py` -- `RegistrerForm` viser hvordan `password_too_short` får teksten fra `feilmeldinger.py`. Nye skjemaer `EndrePassordForm` og `SlettKontoForm`.
- `templates/kontoer/registrer.html` -- mønsteret for skjemaet på S17.
- `templates/studier/slett_notat.html` -- mønsteret for S18 (advarselskort, «Avbryt» før «Slett»).
- `templates/partials/topbar.html` -- «Meny». Nytt punkt «Konto» med samme stil og `aria-current`.
- `templates/partials/meldinger.html` -- statusmeldingen på S17 og S1.
- `templates/kontoer/personvern.html` -- punkt 6, «Sletting av brukerkonto».
- `studier/services/sletting.py`, `studier/services/emner.py` -- `slett_emne` og `slett_filer`. `slett_bruker` legges i `sletting.py`, så kildesjekken (`KildesjekkTest`) fortsatt bare tillater `emner.py` og `sletting.py`.
- `farequiz/feilmeldinger.py` -- tekstene.
- `kontoer/tests_sider.py`, `studier/tests/test_meny.py`, `studier/tests/test_tilgang_urler.py`, `farequiz/tests_axe.py` -- testene som må utvides.
- `prd.md`, `ARCHITECTURE-SPINE.md`, `EXPERIENCE.md` -- FR, AD og skjermlista.

## Tasks & Acceptance

**Execution:**
- [x] `studier/services/sletting.py` -- `slett_bruker(bruker)` som over -- AD-1, AD-14
- [x] `kontoer/forms.py`, `farequiz/feilmeldinger.py` -- `EndrePassordForm` og `SlettKontoForm` med norske tekster
- [x] `kontoer/views.py`, `kontoer/urls.py` -- S17, passordendringen og S18
- [x] `templates/kontoer/konto.html`, `templates/kontoer/slett_konto.html` -- S17 og S18
- [x] `templates/partials/topbar.html` -- «Konto» i menyen
- [x] `templates/kontoer/personvern.html` -- ny tekst om sletting av konto
- [x] `kontoer/tests_konto.py` -- alle radene i matrisen, filene etter commit og meldingen på S1
- [x] `studier/tests/test_meny.py`, `kontoer/tests_sider.py`, `farequiz/tests_axe.py` -- menyen, ny S15-tekst og axe for S17 og S18
- [x] `prd.md` -- nye FR-37 og FR-38, beskrivelsen i 4.1 og videre arbeid (glemt passord står)
- [x] `ARCHITECTURE-SPINE.md` -- AD-1, AD-8, AD-14, AD-15 og URL-ene. Memlog-linje
- [x] `EXPERIENCE.md` -- S17, S18, menyen, sletting og UU-tabellen

**Acceptance Criteria:**
- Given en innlogget bruker, when hen åpner «Meny», then står «Konto» der, og på S17 er punktet markert med `aria-current="page"`.
- Given S15, when den vises, then står det at kontoen kan slettes på kontosiden, og ikke at man må ta kontakt.
- Given full testsuite, when `manage.py test`, axe-testene, `makemigrations --check` og ruff kjøres, then er alt grønt.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK, også S17 og S18
- `uv run python manage.py makemigrations --check --dry-run` -- expected: ingen endringer
- `uv run ruff check .` og `uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- Implementert av en underagent. 909 tester OK, nettlesertestene 74 OK (1 hoppet over, fra før), `makemigrations --check` uten endringer, ruff grønn. CSS-en er ikke bygget på nytt: alle klassene finnes i `static/css/app.css`.
- `slett_bruker` ligger i `services/sletting.py` og kaller `slett_emne` for hvert emne. `emner.py` importerer `slett_filer` fra `sletting.py`, så `slett_emne` importeres inne i funksjonen. Kildesjekken (`KildesjekkTest`) er uendret: mønsteret fanget allerede `bruker` og `user`, og `sletting.py` er tillatt.
- Passordendringen er en egen URL, `/konto/passord/`, med `require_POST`. Ved feil vises S17 på nytt med status 200. `EndrePassordForm` legger feilen fra passordreglene ved «Nytt passord» (Django legger den ved det andre feltet), og feilen for ulike passord ved «Gjenta nytt passord». Teksten for et for kort passord deles med registreringen (`_norske_passordfeil`).
- Andre innlogginger logges ut når passordet endres (Djangos sesjonshash). Det står i FR-37 og har en test.
- Meldingen «Kontoen er slettet.» legges til etter `logout`, fordi utloggingen tømmer sesjonen. Den overlever fordi meldingslageret er standard (`FallbackStorage`, kapsel først).
- S18 har «Slett» utenfor skjemaet (`form="slett-konto"`), så rekkefølgen blir passord → «Avbryt» → «Slett».
- Etter review (koordinator):
  - Testbrukeren (`testbruker.EPOST`) kan verken endre passord eller slettes. S17 viser «Testbrukeren kan ikke endre passord eller slettes.» i stedet for skjemaene, og GET og POST på S18 og POST på passordendringen sender til S17 med den meldingen.
  - `/konto/` og `/konto/slett/` er unntatt i `VilkarMiddleware`, så kontoen kan slettes før vilkårene er godtatt (AD-23 er oppdatert). `/konto/passord/` er ikke unntatt.
  - `slett_bruker` låser brukerraden med `select_for_update`, og filene til notater som kom til mens emnene ble slettet, slettes også etter commit. Nye tester: feil underveis sletter ingenting og legger ikke inn noen filsletting, og et notat som kommer til underveis, slettes med fila.
  - `test_slette_konto` sammenligner nå antallet rader per modell i hele databasen med Karis.
  - GET på `/konto/passord/` sender til `/konto/`, og «Konto» er markert i menyen også når en feil vises under `/konto/passord/`.
  - `SLETTEMONSTER` fanger også `get_user_model()` og `user_model`.
  - Tomt «Nytt passord» gir «Skriv inn et nytt passord.», og et nytt passord som er likt det nåværende, avvises.
  - S15 er datert 06.12.2026. Punkt 6 og 8 sier at slettingen fjerner alt i FåreQuiz, mens tekst som er sendt til Anthropic, og driftslogger følger punkt 4.1 og 2. S18 sier «alt innhold i FåreQuiz».
  - S17 har overskriften «Slett konto» og en forklarende linje over den røde boksen.
- DESIGN.md er ikke endret (ingen ny komponent). Listene over hvor advarselskortet, fareknappen og skjemakortet brukes, nevner ikke S17 og S18.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (12 funn), Edge Case Hunter (8) og Verification Gap (1 hull, 2 andre funn).

- **BH2, EC2 og EC3, testbrukeren på S1 kan bytte passord eller slettes:** high, patch (sperret for testbrukeren).
- **Vilkårene (fra implementeringen), en bruker uten godtatte vilkår kan ikke slette kontoen:** medium, patch (`/konto/` og `/konto/slett/` er unntatt i AD-23, av hensyn til GDPR).
- **VG1, tilbakerulling ved feil underveis er ikke testet:** medium, patch.
- **BH6 og EC1, filer kan bli liggende igjen ved samtidig opplasting:** low, patch (brukerraden låses, og gjenværende filer samles inn).
- **BH7, testen for «ingenting igjen» kan ikke feile:** low, patch (sammenligner globale antall).
- **BH1, EC4, EC5 og EC8, menyen mister `aria-current`, og GET gir 405:** low, patch.
- **VG-annet og EC7, `SLETTEMONSTER` fanger ikke `get_user_model()`:** low, patch.
- **BH10 og BH11, tomt felt for nytt passord og nytt passord likt det gamle:** low, patch.
- **BH3 og BH4, datoen på personvernsiden og hva som faktisk slettes:** low, patch.
- **BH9, FR-37 stemmer ikke med UI-et:** low, patch.
- **BH12, «Slett konto» uten overskrift:** low, patch.
- **BH8 og EC6, ingen grense på gjentatte passordforsøk:** low, avvist. Innloggingen (S1) har ingen slik grense heller. Det må i så fall løses samlet, og står som en kjent begrensning.
- **BH5, specen mangler i diffen:** false. Den er utelatt bevisst.

