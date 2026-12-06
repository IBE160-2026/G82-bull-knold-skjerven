---
title: 'Sammendrag og begrepsliste for hvert notat'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: 'c89886b9e9772c0dff40813ffa8e7be38dacdef0'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Notatsiden (S7) har bare quizer. Studenten vil også ha en rask oversikt over hva notatet handler om og hvilke begreper som er viktige. Sammendrag og begrepsliste står under «videre arbeid» i PRD-en.

**Approach:**
- Hvert notat får et sammendrag og en begrepsliste (begrep og kort forklaring), laget av KI.
- De lages automatisk når notatet lastes opp, også for hvert notat fra en ZIP.
- S7 viser dem i kortet «Sammendrag og begreper» over quizene.
- Det blir en ny FR i PRD-en, og punktet fjernes fra «videre arbeid».

**Beslutninger (Magnus 6.12):**
- **Ingen bakgrunnsarbeider (AD-9):** Nettleseren driver genereringen, som på S8.
  - Etter vanlig opplasting kommer man til S7. Kortet viser «Lager sammendrag …» og driver jobben med HTMX mot et stegendepunkt.
  - Ved ZIP driver S8b også sammendragene, etter quizen for hvert notat, og med ett KI-kall om gangen.
  - Forlates siden før sammendraget er ferdig, fortsetter det når S7 åpnes igjen.
- **Feil:** Et sammendrag som feiler, viser feilteksten fra AD-10 og «Prøv igjen». Det stopper aldri quizene.
- **KI-kontrakten (AD-11):** En ny funksjon i `ki` (`oppsummer(innhold, timeout)`) med structured outputs:
  - Skjemaet er `{sprak, sammendrag (3–6 korte avsnitt, ren tekst), begreper: [{begrep, forklaring}] (5–15)}`.
  - Svaret er på notatets språk.
  - Modellen og `effort` er de samme som for `generer`, og sammendragsprompten har egen versjon.
  - Store PDF-er følger FR-9 via `les_fil`. Det gjøres ingen KI-kall i en transaksjon (AD-19).
- **Testmodus (AD-12):** API-et kalles aldri.
  - Sammendraget lages lokalt og likt hver gang fra teksten i dokumentet: de første setningene og noen begreper som går igjen.
  - Det er tydelig merket «Testmodus», som quizene.
  - Det venter litt med `TESTMODUS_FORSINKELSE` (høyst 3 s), og ikke i det hele tatt under `tving_testmodus()`.
  - `seed_testdata` gir testbrukerens notater sammendrag.
- **Visning:**
  - Sammendraget er merket «Laget av KI» (NFR-9), og `lang` settes når språket ikke er norsk.
  - Begrepene står i en `<dl>`.
  - Sammendraget slettes med notatet og emnet (cascade, AD-14). Det har ingen filer.
- **Dokumentene:** PRD-en, `ARCHITECTURE-SPINE.md` (+ `.memlog.md`), EXPERIENCE.md og eventuelt DESIGN.md oppdateres i samme endring.

## Boundaries & Constraints

**Always:**
- **Modellen:**
  - `Sammendrag` har en `OneToOneField` til `Notat` (cascade).
  - Feltene er `status` (`venter`, `lager`, `ferdig` eller `feilet`), `startet`, `i_gang`, `runde`, `feilkode`, `sprak`, `tekst` og `begreper` (JSON).
  - I tillegg har den `modell`, `prompt_versjon` og `testmodus`.
  - Den har sin egen rad og gjenbruker ikke `Genereringsjobb`. Da gjelder «aktiv jobb» og «én quiz per jobb» fortsatt bare quizer.
- **Skrivingen (AD-1):** Bare `studier/services/sammendrag.py` skriver `Sammendrag`. `last_opp` lager raden (`venter`) i samme transaksjon som notatet.
- **Steget:** Ett steg gjør hele KI-kallet.
  - Raden tas med `filter(pk, status, i_gang=False).update(i_gang=True)`, som AD-9.
  - `venter` blir `lager`, og `startet` settes og committes før KI-kallet.
  - Fristen er 120 s fra `startet`. En `lager`-rad som er eldre, settes til `feilet`/`timeout` når den leses.
  - Formatfeil i runde 1 gir én runde til (FR-13).
- **Tilgang:** Alle ID-er går gjennom `hent_egen` (AD-8). Et notat som er slettet, gir et sluttfragment fra stegendepunktet, ikke 404.
- **Tekstene:** Feiltekstene er de samme som for quizer (`feilmeldinger.generering_feilet`), og «Prøv igjen» er et vanlig skjema (AD-13).
- **Tilgjengelighet:**
  - `aria-live` har bare en kort statuslinje, ikke hele sammendraget.
  - Feil leses opp med `role="alert"`, og fokus flyttes ikke.

**Never:**
- Ingen bakgrunnsarbeider, kø eller strømming.
- Sammendraget kan ikke redigeres, og det kan ikke slettes alene.
- Studenten velger ikke detaljnivå.
- Det har ingen kobling til quizene, dekningsgraden eller feilbanken.
- Det gjøres aldri KI-kall i testmodus eller i tester.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vanlig opplasting | TXT lastes opp på S6 | Man kommer til S7. Kortet viser «Lager sammendrag …», så sammendraget og begrepene, merket «Laget av KI» eller «Testmodus» | N/A |
| Forlatt og åpnet igjen | Raden står i `venter` eller `lager` uten `i_gang` | Når S7 åpnes, går kjeden videre til `ferdig` | N/A |
| Feiler | `oppsummer` gir `timeout` eller `api_feil` | Kortet viser feilteksten med `role="alert"` og «Prøv igjen». Quizskjemaet virker som før | «Prøv igjen» setter raden tilbake til `venter` |
| Formatfeil | Ugyldig svar i runde 1 | Ny runde. Ugyldig i runde 2 gir `feilet`/`format` | AD-10 |
| Henger | `lager` med `startet` over 120 s siden | `feilet`/`timeout` når raden leses | Som FR-15 |
| ZIP | 3 gyldige filer | S8b lager quiz og så sammendrag for hvert notat, ett KI-kall om gangen. Man kommer til S4 når alt er klart | Et sammendrag som feiler, stopper ikke de andre |
| Eldre notat | Notat uten `Sammendrag`-rad | Kortet viser «Lag sammendrag» (POST) | N/A |
| Annens notat | Karis ID i URL-en | 404, og ingenting endres | AD-8 |
| Slettet notat | Steget kalles etter `slett_notat` | Et sluttfragment med status 200 og ingen ny spørring | N/A |
| Testmodus | Hvilken som helst fil, også en ugyldig PDF | Et lokalt sammendrag merket «Testmodus», som er likt hver gang, uten nettverk | En fil uten tekst gir et kort merket sammendrag |
| Engelsk notat | `sprak` = `en` | Sammendraget og begrepene har `lang="en"` | N/A |

</frozen-after-approval>

## Code Map

- `ki/generering.py` -- `generer`, `_fra_modell` (unntakene og feilkodene), `_innhold_blokker` (PDF som `document`), `EFFORT`, `FALLBACK_BETA` og `PROMPT_VERSJON`. Kallet og unntakene trekkes ut, så `oppsummer` bruker dem uten å endre fingeravtrykket til quizprompten.
- `ki/__init__.py` -- de offentlige navnene, `er_testmodus` og `testmodus_forsinkelse`.
- `ki/fil.py` -- `les_fil` og `_pdf_tekst`. Testmodus trenger tekst fra en PDF som sendes hel.
- `ki/tests_generering.py` -- `FalskKlient`, `modellsvar`, `statusfeil` og fingeravtrykket. `PROMPT_VERSJON = ` kan bare stå i `generering.py`.
- `studier/models.py` -- `Notat`, `Genereringsjobb`, `Feilkode` og `Jobbstatus`.
- `studier/services/generering.py` -- `kjor_steg`, `aktiv_jobb` og `TIDSFRIST`. Mønsteret for steg og frist.
- `studier/services/notater.py` -- `last_opp`, som lager raden.
- `studier/services/zip.py`, `studier/views.py` (`_zip_rader`, `_gjeldende`, `_zip_kontekst`, `_alt_klart`, `zip_steg` og `_vis_notat`) -- S8b og S7.
- `templates/studier/notat.html`, `_zip_*.html`, `static/js/fremdrift.js` -- S7, S8b og feilen ved spørringen.
- `studier/tilgang.py` (`EIERVEI`), `studier/tests/fabrikk.py` (`lag_kjede`), `studier/tests/test_tilgang_urler.py` (`OPPSETT`) -- tilgangstestene som går gjennom alle modeller og URL-er.
- `studier/management/commands/seed_testdata.py` -- seed (AD-21).

## Tasks & Acceptance

**Execution:**
- [x] `ki/generering.py`, `ki/oppsummering.py`, `ki/__init__.py` -- `oppsummer(innhold, timeout) -> SammendragUtkast` med skjema, prompt, `OPPSUMMERING_VERSJON` og sjekk. Det lokale sammendraget i testmodus. Felles hjelper for kallet og feilkodene.
- [x] `studier/models.py` + migrering `0005` -- `Sammendragstatus` og `Sammendrag`
- [x] `studier/services/sammendrag.py` -- `opprett_sammendrag`, `prov_igjen`, `kjor_sammendrag` og `lag_synkront`. `last_opp` lager raden
- [x] `studier/tilgang.py` -- `Sammendrag` i `EIERVEI`
- [x] `studier/views.py`, `studier/urls.py` -- S7-kortet, `POST /notater/<id>/sammendrag/` (lag og prøv igjen) og `POST /notater/<id>/sammendrag/steg/`. S8b driver sammendragene
- [x] Maler og `static/js/fremdrift.js` -- `_sammendrag.html` og `_sammendrag_steg.html`, S7 og S8b-kortene
- [x] `seed_testdata` -- sammendrag for testbrukerens notater
- [x] Tester -- hver rad i matrisen, `ki` (forespørselen, feilkodene og testmodus), HTMX-flyten på S7, ZIP-flyten, tilgang, cascade og axe for S7 i hver tilstand
- [x] `prd.md`, `ARCHITECTURE-SPINE.md` (+ memlog) og `EXPERIENCE.md` -- ny FR-36, AD-1, AD-9, AD-10, AD-11, AD-12, AD-14, datamodellen og URL-ene

**Acceptance Criteria:**
- Given et notat lastet opp i testmodus, when S7 åpnes med JavaScript, then står sammendraget og en `<dl>` med begreper i kortet «Sammendrag og begreper» uten ny innlasting.
- Given full testsuite, `--tag nettleser`, `makemigrations --check` og ruff, when de kjøres, then er alt grønt.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK
- `uv run python manage.py makemigrations --check --dry-run` -- expected: «No changes detected»
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- **Modellen:** `Sammendrag` er en egen rad (OneToOne til `Notat`, cascade) og ikke en `Genereringsjobb`. Da gjelder `aktiv_jobb`, «én quiz per jobb» og S8 fortsatt bare quizer. Migreringen er `0005_sammendrag` og har ingen datamigrering.
- **Eldre notater:** Notater fra før endringen får ingen rad, men kortet har knappen «Lag sammendrag». Ellers ville det å åpne et gammelt notat gi et KI-kall av seg selv med ekte nøkkel.
- **Steget:** `services.sammendrag.kjor_sammendrag` gjør hele KI-kallet i ett steg, med `i_gang` og frist som i AD-9. `utlop` setter en `lager`-rad over 120 s til `feilet`/`timeout`. S7 kaller den før visningen, og steget og S8b gjør det også.
- **`ki`:** `ki/oppsummering.py` har `oppsummer`, `SKJEMA`, `SYSTEMPROMPT`, `OPPSUMMERING_VERSJON` og den lokale testmodusen.
  - Kallet og feilkodene er trukket ut av `_fra_modell` til `generering.kall_modell`, og `notat_blokk` er felles. Fingeravtrykket for quizprompten er uendret.
  - Versjonen heter `OPPSUMMERING_VERSJON` og ikke `..._PROMPT_VERSJON`, fordi testen godtar «`PROMPT_VERSJON = `» bare i `generering.py`. Den har et eget fingeravtrykk i `ki/tests_oppsummering.py`.
- **Testmodus:** Sammendraget merkes «Testmodus» i stedet for «Laget av KI», fordi det ikke er laget av KI. Forsinkelsen er `min(TESTMODUS_FORSINKELSE, 3)`, og den er 0 etter `tving_testmodus()`. En PDF som ellers sendes hel, leses med pypdf. En fil uten tekst, også en ødelagt PDF, gir et kort merket sammendrag og ikke en feil.
- **Avvik fra «samme tekster»:** `format` og `for_lite_innhold` nevner quizen. `feilmeldinger.sammendrag_feilet` har derfor egne tekster for de to, og ellers de samme som `generering_feilet`.
- **S8b:**
  - `_gjeldende` gir `(jobb, sammendrag)`. Rekkefølgen er først det som er i gang, så quizen og sammendraget for hvert notat i rekkefølge.
  - Signaturen er `pk:status:sammendragstilstand`. Statuslinjen er «N av M quizer og K av M sammendrag er klare.».
  - En ny feil i sammendraget får `role="alert"` uten fokus, og en gammel quizfeil leses ikke opp på nytt.
  - S8b går til S4 når quizene og sammendragene er ferdige (eller mangler). «Prøv sammendraget igjen» poster `zip`, så man kommer tilbake til S8b.
- **S7:** htmx og `fremdrift.js` lastes bare mens sammendraget lages. `fremdrift.js` viser nå også nettverksfeil i `#sammendrag-status` for `#sammendrag-spor`.
- **Seed:** `lag_synkront` for alle tre notatene. `telling()` i `test_seed` teller sammendrag.
- **Tilgang:** `Sammendrag` står i `EIERVEI`, og `lag_kjede` lager en ferdig rad. `OPPSETT` har `studier:sammendrag` og `studier:sammendrag_steg`.
- **Testene:**
  - `ki/tests_oppsummering.py` har 16 tester.
  - `studier/tests/test_sammendrag.py` har 27 tester.
  - Det kom én test i `test_seed` og `Sammendrag` i `CascadeTest`.
  - `tests_axe` har fem tester for S7: lager, ferdig, feilet, ingen serverkontakt og en ekte HTMX-runde til ferdig.
  - Statuslinjene i `test_zip.py` er oppdatert.
- **Dokumentene:** PRD-en har FR-36 (ny 4.9), ordlisten, UJ-2, NFR-3, NFR-7, NFR-9, ikke-mål og 7.1/7.2. `ARCHITECTURE-SPINE.md` er endret i AD-1, AD-9, AD-10, AD-11, AD-12, AD-14, URL-ene, strukturen, ER-diagrammet og kapabilitetstabellen, og `.memlog.md` har fått en linje. EXPERIENCE.md er endret i S7, S8b, komponentene, tilstandene og tilgjengeligheten. DESIGN.md har fått «Sammendragskort». Det kom ingen nye Tailwind-klasser, så CSS-en ble ikke bygget på nytt.
- **Kjent:**
  - Er S7 og S8b åpne samtidig for samme ZIP, kan det gå to KI-kall samtidig, et sammendrag fra S7 og en quiz fra S8b. Det blir aldri to for samme rad.
  - Krasjer serveren midt i et kall, blir `i_gang` stående til fristen på 120 s gir `timeout`. Det er det samme som for jobbene.
- **Verifisering 6.12:**
  - `manage.py test` ga 833 OK.
  - `--tag nettleser` ga 67 OK (1 skipped, som før).
  - `makemigrations --check` ga «No changes detected».
  - `ruff check` og `ruff format --check` var grønne.

- **Rettet etter review 6.12:**
  - Raden tas og settes til `lager` i samme oppdatering, så en krasj aldri etterlater `venter` med `i_gang`.
  - S8b lager alle quizene først og så sammendragene, og S8b-GET gir `timeout` for alle sammendrag som henger.
  - Signaturen på S8b har statusen til sammendraget (`venter` og `lager` hver for seg), og quizen og sammendraget sammenlignes hver for seg.
  - Notater uten sammendrag vises som «Sammendrag: lag det på notatsiden» og telles ikke i «K av L».
  - `sprak` må være en enkel BCP 47-kode, ellers blir den `nb`. Linjeskift i et avsnitt slås sammen, og tomme begreper tas bort.
  - Grensen er opptil 6 avsnitt og 15 begreper, og de første beholdes. Det endrer «3–6» og «5–15» fra intent til «opptil» i prompt, PRD og spine.
  - Et tekstnotat under 20 tegn gir `for_lite_innhold` før kallet, også i testmodus.
  - Testmodus bruker linjene når teksten ikke har setninger.
  - Ved nettverksfeil på S7 viser kortet en lenke som laster siden på nytt.
  - Feilen på S8b vises uten «Prøv igjen.», og overskriften er «Lager quizer og sammendrag».
  - Fingeravtrykket for `OPPSUMMERING_VERSJON` «1» er byttet, fordi versjonen aldri er sluppet.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (14 funn), Edge Case Hunter (9) og Verification Gap (2 hull, 1 annet funn).

- **BH2, EC1, EC2 og EC9, en rad henger fast i `venter` med `i_gang=True` og stopper S8b:** high, patch (`i_gang`, `lager` og `startet` settes i én `update`).
- **BH7, sammendrag går foran ventende quizer på S8b, mot FR-36:** medium, patch (alle quizer først, så sammendragene).
- **VG1, et sammendrag som henger, er ikke testet via S8b:** patch.
- **BH1 og EC7, signaturen skiller ikke `venter` fra `lager`, og `sammendrag_endret` avhenger av quizen:** low, patch.
- **EC6, `mangler` på S8b:** low, patch.
- **BH3 og EC5, `sprak` sjekkes ikke:** low, patch (BCP 47, ellers `nb`).
- **BH4 og EC4, blanke linjer i et avsnitt:** low, patch (slås sammen).
- **BH5 og EC8, grensene stemmer ikke med PRD-en:** low, patch («opptil» 6 og 15, de første N beholdes).
- **BH6, tomme begrepsrader feiler hele svaret:** low, patch.
- **BH8, `for_lite_innhold` brukes aldri:** low, patch.
- **EC3, `lokalt_sammendrag` uten punktum:** low, patch.
- **BH9, runde 2 får ikke ny frist:** low, avvist. Samme regel som for quizjobber (AD-9): fristen gjelder hele jobben.
- **BH10, nettverksfeil på S7 uten vei videre:** low, patch.
- **BH11 og BH12, dokumentene for S8b og dobbel feiltekst:** low, patch.
- **BH13, tester for punktene over:** patch, sammen med hvert punkt.
- **BH14, docstringen i `ki/__init__.py`:** low, patch.
- **VG2, en ZIP fra før FR-36 sendes videre med `mangler`:** defer.
- **VG-annet, gammel `vist`-signatur i overgangen:** low, avvist. Gjelder bare åpne faner i overgangen og gir i verste fall en ekstra opplesing.

