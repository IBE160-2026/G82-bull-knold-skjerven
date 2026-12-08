# README med prosess, test med ekte modell og .mailmap

## 2026-12-07 kl. 20:34 — MagnusGjerstad

### Oppgave
Magnus ba om dette før innleveringen:
- Gjøre som foreslått i [for-innlevering](969-2026-12-07-20-08-21-for-innlevering.md): README-en skal lenke til prosessen og være ærlig om skippertaket.
- Rydde repoet så det er godt strukturert.
- Teste med ekte modell på tre PDF-er han la inn, med hans nøkkel.
- Finne ut hvem `TesAgi` og «Your Name» er, og lage `.mailmap`.
- Pushe alt og oppsummere kort hva som er obligatorisk og hva som er nice-to-have.

### Plan
- **Forfattere:** sjekke e-post, GitHub-innlogging og innholdet i commitene.
- **Modelltest:** et skript som bruker de samme funksjonene som appens jobb (`les_fil`, `generer` + `sjekk`, `oppsummer`, frist 120 s). Fire kall per PDF, så manuell vurdering av alle spørsmålene.
- **README:** nye seksjoner for tester, mappestruktur, prosess og KI-bruk, og kjente begrensninger, med skjermbilder fra Playwright. `SEKSJONER` i `farequiz/tests_readme.py` følger med.

### Resultat
- **Forfattere:** «Your Name» er Christian. BMAD-konfigurasjonen i `1b20358` har `user_name: Chbul`. `TesAgi` er emnestaben: `TesAgi-HiMolde` har committet i 6 andre gruppers repoer. Magnus bekreftet at `MAGSKJ` (`maskj9635`) er Martin, selv om 45 av loggene i denne mappa er committet derfra. `.mailmap` samler alt under Christian (134), Martin (133) og Magnus (115), og merker Bård og TesAgi som emnestab.
- **Modelltest:** `claude-sonnet-5-5`, prompt 2, sammendrag 1. Testen kjørte på AIKI100 Tilstandsrom (nynorsk), IBE430 forelesning 2 og IBE430 forelesning 4.
  - Alle 12 kallene besto `sjekk` og stoppet med `end_turn`.
  - Det lengste tok 60 s, mot fristen på 120 s.
  - Claude vurderte 148 av 150 spørsmål som gode (98,7 %). Vurderingen er ikke godkjent av gruppa.
  - Skrevet inn som avsnitt 8 i `ki-kvalitet-6-4.md`, og skriptet ligger i `scripts/test_ekte_modell.py`.
  - PDF-ene er flyttet til `lokalt/`, som er git-ignorert. De er forelesninger fra andre emner og skal ikke i repoet.
- **README:**
  - «Hva appen gjør» er oppdatert med alle funksjonene og to skjermbilder (`docs/skjermbilder/`).
  - Nye seksjoner: «Kjøre testene», «Mappestruktur», «Prosess og KI-bruk» og «Kjente begrensninger».
  - Prosessavsnittet har en tabell fra plan til kode med lenker, seks eksempler på at gruppa styrte eller rettet KI, og en ærlig tidslinje: 88 commits i planleggingen, 243 commits 20.–30.11, 6.12 rett på `main` uten review fra gruppa, ingen PR-er etter 29.11 og ingen GitHub Issues.
  - Teksten om mock-svarene var utdatert og er rettet. De er ekte genereringer fra 1.12.
- **Rydding:** Strukturen var allerede ryddig. Det er ingen hemmeligheter, byggefiler eller løse filer i roten. Det som manglet, var oversikten, og den står nå i README-en. Ingen filer er slettet eller gitt nytt navn, fordi mange specs og logger lenker til dem.
- **Tester:** ruff er grønn, og 918 tester besto. Alle 26 relative lenker i README-en finnes.
- **CI:** CI på `main` hadde feilet siden 6.12 (`415489e` og senere). Én axe-test, `test_mobil_s11_resultat_riktige_svar_apne`, meldte target-size for en «Meld som feil»-lenke.
  - Årsaken: lenken lå delvis under det sticky toppfeltet etter at tastaturet rullet ned til «Vis riktige svar». Lokalt var 6 px synlig.
  - Testen feilet på Linux, men ikke på Windows, fordi skriftene gir ulik layout. Det er ikke en feil i appen.
  - Rettet i `11b337c`: axe sjekker fra toppen av siden etter at boksen er åpnet. Alle 74 nettlesertester besto lokalt, og det gjorde også requirements, migreringer, ruff og 918 tester.
  - Ved første sjekk så det ut som GitHub ikke startet noen kjøring for pushene 7.12 kveld. Det stemte ikke: «Tester» kjørte og ble grønn på både `11b337c` og loggcommiten etter den (sjekket 8.12 med `gh run list`).
- **Lærdom:** tekst med æøå i en bash-heredoc ble skrevet som Windows-1252 og måtte konverteres. Bruk Write-verktøyet eller Python med `encoding="utf-8"`.

### Åpne punkter
- Fyll ut `brukertest-6-5.md` med deltakere og funn, og sett 6.5 til `done` (obligatorisk).
- Dokumenter klonetesten på macOS/Linux i 6.2, og sett 6.2 til `done` (obligatorisk).
- Skriv refleksjonsrapporten, del 2 (obligatorisk).
- Sjekk at CI er grønn på siste commit før fristen (obligatorisk). Den er grønn per 8.12.
- Gruppa går over og godkjenner Claudes vurdering i avsnitt 8 av `ki-kvalitet-6-4.md`.
