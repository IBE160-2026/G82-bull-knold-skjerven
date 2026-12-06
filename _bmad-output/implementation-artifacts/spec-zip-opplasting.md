---
title: 'Laste opp flere notater som ZIP, med én quiz per notat'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: '991e08b4a487c0f02e31bac9676d375b5c5a2cc2'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Har man mange forelesningsnotater, må man i dag laste opp og lage quiz for hvert av dem for seg (tilbakemelding fra Magnus 6.12). Det er tregt, og ZIP-opplasting står som framtidig arbeid i PRD-en.

**Approach:**
- På opplastingssiden (S6) kan man også velge en ZIP-fil, sammen med vanskelighetsgrad og antall spørsmål.
- Hver gyldig fil i ZIP-en blir ett notat i emnet, nøyaktig som om den var lastet opp for hånd.
- Appen lager én quiz per notat, én etter én, på en fremdriftsside som viser status for hvert notat.
- Ugyldige filer hoppes over og vises med grunnen.
- Grensen per fil økes fra 5 til 50 MB, også ved vanlig opplasting.

**Beslutninger (Magnus 6.12):**
- **Quizer:** én quiz per notat, med nivå og antall valgt én gang for hele ZIP-en.
- **Ugyldige filer:** De hoppes over og vises med grunnen. Det gjelder feil format, over 50 MB, tom fil og fil som ikke kan leses.
- **Grenser:** ZIP-en kan være på maks 500 MB og ha maks 50 filer. Hver fil kan være på maks 50 MB, også ved vanlig opplasting, og det endrer FR-8.
- **Store PDF-er:** En PDF som er for stor til å sendes hel (over 20 MB), får teksten trukket ut og sendt som tekst, som DOCX og TXT. Skannede sider og bilder går da tapt. En PDF uten tekst gir «for lite innhold» (AD-10). Grensen på 20 MB gir margin under API-grensen på 32 MB per forespørsel, når base64 gjør fila en tredjedel større. Det endrer FR-9.

## Boundaries & Constraints

**Always:**
- **Hver fil:** går gjennom de samme reglene og tjenestene som én opplastet fil (`valider_fil`, `last_opp`). Ingen egen vei til `Notat` (AD-1).
- **Generering:** bruker den samme jobben og de samme stegene som S8 (AD-9 og AD-10). Én jobb per notat, og jobbene kjøres én om gangen, ikke parallelt. Ingen KI-kall i en transaksjon (AD-19).
- **Sikker utpakking:**
  - Mapper flates ut, og bare filnavnet brukes.
  - Mapper, skjulte filer og `__MACOSX/` hoppes over.
  - Hver fil leses med en grense på 50 MB ukomprimert, og ZIP-en avvises hvis summen ukomprimert er over 500 MB (zip-bombe).
  - En ZIP inne i en ZIP hoppes over.
- **Ugyldig ZIP:** En ZIP som ikke kan åpnes, eller som ikke har noen gyldige filer, gir en feilmelding på S6, og ingenting lagres.
- **Vilkår og tilgang:** Opplasting krever godtatte vilkår (AD-23), og alt er egne data (AD-8).
- **Uten JavaScript:** Opplasting virker med vanlig skjema. Fremdriftssiden krever JavaScript, som S8 (AD-13).
- **Dokumentene:** PRD (FR-8 og en ny FR for ZIP), arkitekturen (AD-9 og AD-14, datamodellen) og EXPERIENCE.md oppdateres i samme endring.

**Never:**
- Ingen bakgrunnsarbeidere eller køsystem.
- Ingen temaer eller gruppering av notater.
- Ingen endring av hvordan en quiz tas eller av dekningsgraden.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vanlig ZIP | 3 gyldige filer, Middels, 10 | 3 notater, fremdriftssiden lager 3 quizer etter hverandre, og man kommer til S4 når alt er ferdig | N/A |
| Blandet ZIP | 2 gyldige, 1 MP4, 1 tom | 2 notater og quizer. Siden viser «Hoppet over: video.mp4 (formatet støttes ikke), tom.txt (fila er tom)» | N/A |
| Mapper | `uke1/a.pdf`, `__MACOSX/._a.pdf` | Ett notat «a», og `__MACOSX` ignoreres | N/A |
| For mange | 51 filer eller over 500 MB | Ingenting lagres | Feilmelding på S6 med grensen |
| Ingen gyldige | Bare bilder | Ingenting lagres | Feilmelding på S6 |
| Ødelagt ZIP | Ikke en gyldig ZIP | Ingenting lagres | Feilmelding på S6 |
| Én jobb feiler | Fil 2 gir `timeout` | Fil 2 viser feilen og «Prøv igjen», og fil 3 kjøres videre | Som S8 (AD-10) |
| Stor PDF | PDF på 40 MB med tekst | Godtas, og teksten sendes til modellen i stedet for hele PDF-en | Skannet PDF uten tekst gir «for lite innhold» |
| Testmodus | ZIP med testdokumenter | Mock-svar, med 10 s per quiz (AD-12) | N/A |

</frozen-after-approval>

## Code Map

- `studier/services/notater.py` -- `MAKS_STORRELSE` (5 MB, l. 21), `ENDELSER`, `valider_fil`, `last_opp` og `navn_fra_fil`. ZIP-utpakkingen legges i en ny tjeneste som kaller `last_opp` per fil.
- `studier/forms.py` -- `NotatForm`. Valgene for nivå og antall finnes i `NyQuizForm`.
- `studier/views.py` -- `last_opp` (l. 191) og S8-viewene `jobb` og `steg`.
- `studier/services/generering.py` -- `opprett_jobb`, `aktiv_jobb`, `kjor_steg`. Én aktiv jobb per notat.
- `templates/studier/last_opp.html`, `static/js/opplasting.js` -- S6 med `accept=".pdf,.docx,.txt"` og `data-maks`. Klientsjekken må tillate `.zip`.
- `templates/studier/jobb.html`, `_fremdrift.html`, `_steg.html` -- S8. Fremdriftssiden for ZIP gjenbruker fragmentene.
- `ki/generering.py` l. 266–277 -- PDF sendes som base64-`document`. `ContentTooLargeError` gir `for_stor` (l. 244).
- `farequiz/feilmeldinger.py` -- tekstene til brukeren.
- `prd.md` FR-8 og «Flere formater» (l. 383). `ARCHITECTURE-SPINE.md` AD-9, AD-11 og AD-14.

## Tasks & Acceptance

**Execution:**
- [x] `studier/models.py` + migrering -- `Zipopplasting` (emne, opprettet, nivå, antall, overhoppede filer som JSON) og `Genereringsjobb.zipopplasting` (valgfri FK)
- [x] `studier/services/zip.py` -- sikker utpakking og `last_opp` per fil i én transaksjon for radene. Filene slettes ved feil (AD-14). Oppretter én jobb per notat
- [x] `studier/services/notater.py` -- `MAKS_STORRELSE` = 50 MB
- [x] `studier/forms.py`, `studier/views.py`, `studier/urls.py` -- S6 godtar ZIP med nivå og antall. Ny fremdriftsside `/zip/<id>/`, der jobbene drives én om gangen med de eksisterende stegene
- [x] Maler og `static/js/opplasting.js` -- ZIP-valg på S6, fremdriftssiden og lista over hoppede filer
- [x] `ki/fil.py`, `ki/generering.py`, `pyproject.toml` -- `les_fil` gir tekst i stedet for hel PDF når PDF-en er over 20 MB, med `pypdf`. Legg til med `uv add pypdf`, eksporter `requirements.txt` og før versjonen inn i Stack-tabellen
- [x] Tester -- hver rad i matrisen, utpakking (mapper, `__MACOSX`, zip-bombe, ZIP i ZIP) og tilgang, pluss en axe-tilstand for fremdriftssiden
- [x] `prd.md`, `ARCHITECTURE-SPINE.md` (+ memlog) og `EXPERIENCE.md` -- FR-8, FR-9, ny FR, AD-9, AD-11, AD-14, datamodellen og stacken

**Acceptance Criteria:**
- Given en ZIP med 3 gyldige filer, when brukeren laster opp med Middels og 10, then finnes 3 notater med hver sin quiz i S4, i S7 og i navigasjonspanelet.
- Given full testsuite og `--tag nettleser`, when de kjøres, then er alt grønt.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (16 funn), Edge Case Hunter (11) og Verification Gap (3 hull).

- **BH1 og EC3, «Prøv igjen» kan lage en dobbel quiz:** medium, patch (bare når siste jobb er `feilet`).
- **BH2, BH3, EC4, EC5 og EC6, ZIP-jobber i `venter` og jobber fra S7:** medium, patch.
  - S7 sender til S8b når notatet har en ZIP-jobb.
  - Ved «Prøv igjen» sendes man til en ukoblet aktiv jobb.
  - Køen pauses når man forlater S8b (AD-9).
- **BH4, skrivelåsen holdes under utpakkingen:** medium, patch (lese og validere før transaksjonen).
- **BH5 og EC10, grunnene for filer som hoppes over:** medium, patch («filen kan ikke leses» for en ødelagt fil med støttet endelse).
- **BH6, cp850-navn fra Windows Explorer:** medium, patch.
- **BH7, like filnavn fra ulike mapper:** low, avvist. Navnet kan endres (FR-32), og det trengs ny logikk for å skille dem.
- **BH8, FR-33 og sendingen til S4:** low, patch i PRD-en. S8b uten rader: low, avvist.
- **BH9, live-regionen på S8b:** medium (UU), patch.
- **BH10, ZIP-valgene vises alltid:** low. Patch for `aria-describedby`. Resten er avvist.
- **BH11, `lag_kjede` lager alltid en ZIP:** medium (skjuler regresjoner), patch.
- **BH12 og VG2, «too long» uten test:** patch.
- **BH13, øvre grense for pypdf:** low, patch.
- **BH14, «fila» og «filen»:** low, patch.
- **BH15, filer mangler i diffen:** false. Specen, `uv.lock` og `requirements.txt` var bevisst utelatt.
- **BH16, ZIP-filas navn lagres ikke:** low, avvist.
- **EC1, LZMA- og zstd-feil gir 500:** low, patch.
- **EC2, ingen grense for antall oppføringer:** low, patch.
- **EC7, pypdf trekker ut teksten to ganger uten tidsgrense:** maybe-false/medium, defer.
- **EC8, kryptert stor PDF gir `api_feil` i en evig løkke:** low, patch.
- **EC9, xhr-timeout på 300 s for store ZIP-er:** medium, patch.
- **EC11, påstanden om én jobb om gangen:** samme rotårsak som EC5, patch.
- **VG1, ZIP-sjekken i JS kjøres ikke:** patch (nettlesertest).
- **VG3, `Zipopplasting` er ikke med i cascade-testene:** patch.
