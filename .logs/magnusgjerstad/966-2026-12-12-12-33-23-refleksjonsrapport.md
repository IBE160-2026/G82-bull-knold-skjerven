# Refleksjonsrapport

## 2026-12-12 kl. 12:33 — magnusgjerstad

### Oppgave
Magnus limte inn malen for refleksjonsrapporten med sine egne betraktninger under punktene. Ut fra dem skulle det lages et dokument som er klart for levering:
- Tonen skal være litt akademisk, men muntlig, som en flink førsteårsstudent.
- Magnus' merknader i store bokstaver beholdes, så Christian og Martin og agentene deres ser ekstra på dem.
- Konklusjonen fylles ut, og Magnus' personlige refleksjon (7.4) skrives.
- Vedlegget får tre skjermbilder.
- Hjelpetekstene i malen står til rett før innlevering.

### Plan
- 10 avklaringsspørsmål ble besvart:
  - plassholdere for Christian og Martin
  - sammenslåingsmøter for brief, PRD og UX
  - en tredje utfordring fra loggene, merket som skrevet av Claude
  - ingen setning om at KI hjalp med rapporten
  - Magnus' bakgrunn og skuffelsen etter første build
- De to arkitekturene ble funnet i PRD-addendumet fra 11.11: Django mot FastAPI/Flask og Next.js.
- Årsaken til CSS-feilen ble funnet i designloggen: malene hadde ingen klasser, og Tailwind nullstiller nettleserens stil.
- Skjermbildene ble tatt med `farequiz.tests_designbilder` i PC-størrelse: S4, S9 og S11.

### Resultat
- [refleksjonsrapport.md](../../refleksjonsrapport.md) i repo-roten, og bildene i `docs/refleksjon/` (1-emneside, 2-quiz, 3-resultat). Commit `ef16a44`, pushet til `main`.
- Øverst i rapporten står en merknad om at hjelpetekstene og alle merknader fjernes rett før innlevering.
- Magnus' merknader er beholdt som `> ⚠️ MERKNAD TIL GJENNOMGANG`. Der Claude har funnet svar, står svaret i kursiv. Nye merknader:
  - stavemåten til Martins navn (Glomnæs eller Gomnæs)
  - utfordring 3 (MPO) er skrevet av Claude
  - avsnittet om konsekvenser og AI Act i 5.2
  - ordantallet
- Fakta som ble sjekket: 28 stories i epic 1–6 og 3 i epic 7, rundt 460 commits, 936 tester funnet (designbildetestene kjørte OK).

### Åpne punkter
- Rapporten er ca. 5100 ord uten hjelpetekster, før Christian og Martin har skrevet 7.4. Den må kortes til 5000 ord eller mindre.
- Christian og Martin fyller inn gruppeinformasjon og 7.4, og bekrefter opplysningene om seg selv og 2.2.
- Martin går ekstra gjennom kapittel 5, som Magnus har bedt om.
- Før innlevering: fjern hjelpetekstene og merknadene, og fyll inn ordantallet.

## 2026-12-12 kl. 12:50 — magnusgjerstad

### Oppgave
Kutte rapporten til rundt 3500 ord, slik at det er plass til 7.4 fra Martin og Christian.

### Plan
- Kortet ned alle seksjonene uten å fjerne poengene til Magnus. Mest ble kuttet i 2.2, 2.4, 3.1, 3.3, 5.5, 6.1 og kapittel 7.
- Hjelpetekstene og merknadene står fortsatt.

### Resultat
- Uten hjelpetekster og merknader er rapporten nå ca. 3000 ord, med Magnus' 7.4 (ca. 330 ord). Merknaden øverst sier hvor mye plass som er igjen.
- Merknaden om ordantall nederst er fjernet, fordi den ikke lenger gjelder.

### Åpne punkter
- Punktet om at rapporten var for lang, er løst. De andre punktene fra økten over gjelder fortsatt.

## 2026-12-14 kl. 19:00 — magnusgjerstad

### Oppgave
Status på refleksjonsrapporten, og å rette Martins etternavn til «Glomnæs» (bekreftet av Magnus). Committe og pushe.

### Plan
- Hentet Christians endringer fra 13.12: gruppeinformasjon, bekreftelse av 2.2 og hans 7.4.
- Byttet «Gomnæs» med «Glomnæs» i appen, i testen, i prototypen og i merknaden i rapporten. De gamle loggene er ikke endret.

### Resultat
- `357321c`: Navnet er rettet i `templates/base.html` (bunnteksten), `brukervilkar.html`, `personvern.html`, `kontoer/tests_sider.py` og `prototype/index.html`. Testene for kontoer passerer (83 OK), og ruff er grønn.
- Rapporten er ca. 3400 ord uten hjelpetekster, med 7.4 fra Magnus og Christian.

### Åpne punkter
- Martin mangler studentnummer og e-post, bekreftelse av 2.2, gjennomgang av kapittel 5 og sin egen 7.4.

## 2026-12-14 kl. 19:09 — magnusgjerstad

### Oppgave
Magnus: Martins agent mente at det som står om JavaScript i rapporten er feil. Stemmer det? Etterpå: navnet er likevel «Gomnæs».

### Plan
- Sjekket rapporten mot koden. JavaScript nevnes bare i 2.3 («litt HTMX og JavaScript»), og det stemmer med `static/js/` (HTMX og seks små skript) og med AD-13.
- Gikk gjennom Martins branch `refleksjon-martin-kap5` (4 commits 14.12). Ingen av dem gjelder JavaScript.
- Reverterte 357321c.

### Resultat
- `7644665`: Appen, testen, prototypen og merknaden i rapporten er tilbake på «Gomnæs». Testene for kontoer passerer. «Glomnæs» i 2.2 i rapporten rettes når Martins branch merges, og branchen merger uten konflikt.

### Åpne punkter
- Martins branch `refleksjon-martin-kap5` er ikke merget. Gruppa må avgjøre om Martins forslag i 5.3–5.5 skal erstatte teksten som står der nå, eller legges til.

## 2026-12-14 kl. 19:10 — magnusgjerstad

### Oppgave
Hente Martins branch `refleksjon-martin-kap5` og merge den inn i main.

### Plan
- Merget de fire commitene fra 14.12 med `--no-ff`. Det ble ingen konflikter.

### Resultat
- `0d1aa36`: Martins gruppeinformasjon, 2.2 (innkjøpsrådgiver i Modum kommune, ett barn, «Gomnæs»), AI Act-avsnittet med artikkel 50, forslagene hans i 5.3–5.5 og hans 7.4 ligger nå i main.
- Rapporten er ca. 3960 ord uten hjelpetekster og merknader, med 7.4 for alle tre.

### Åpne punkter
- De tre avsnittene merket «Forslag til tekst fra Martin» i 5.3–5.5 står ved siden av den gamle teksten. Før innlevering må gruppa velge mellom dem eller slå dem sammen.

## 2026-12-14 kl. 19:13 — magnusgjerstad

### Oppgave
Slå sammen Martins forslag med teksten som sto i 5.3–5.5, fjerne hjelpetekstene og fylle inn ordantallet.

### Plan
- Magnus skrev «5.3 og 5.5». 5.4 hadde også et forslag fra Martin, så alle tre ble slått sammen.
- Merknadene ble fjernet sammen med hjelpetekstene, slik merknaden øverst i rapporten sa. Alle var besvart.
- Fjernet hjelpetekstene, merknadene og «Forventet lengde» med et skript. Diffen viser at bare de tre avsnittene i 5.3–5.5 ble skrevet om.

### Resultat
- `90447fc`: Rapporten er ferdig, med ca. 3870 ord (bildelenkene er ikke telt med).
- **5.3:** «KI bør brukes til å tenke bedre» er lagt til.
- **5.4:** Bokføring, tekstskriving og søk er lagt inn før poenget om sikkerhet.
- **5.5:** Personlige abonnementer og eierskap er vevd inn.

### Åpne punkter
- Last opp `refleksjonsrapport.md` på WISEflow innen 15.12 kl. 15. Avklar om én laster opp for gruppa, og sjekk om bildene vises. De ligger i `docs/refleksjon/` i repoet.

## 2026-12-14 kl. 19:26 — magnusgjerstad

### Oppgave
Lage en ZIP med rapporten og bildene, committe den og pushe til main.

### Plan
- Pakket `refleksjonsrapport.md` og `docs/refleksjon/*.png` med samme mappestruktur som i repoet, slik at bildelenkene virker etter utpakking.

### Resultat
- `4250ca3`: `refleksjonsrapport-G82.zip` (575 kB) ligger i repo-roten.

### Åpne punkter
- Hvis rapporten endres, må ZIP-fila lages på nytt. Ellers er det ingen nye punkter. Opplastingen på WISEflow står fortsatt i issues.md.

## 2026-12-14 kl. 19:37 — magnusgjerstad

### Oppgave
Sjekke om repoet er ryddig nok for innlevering, og slette de gamle branchene på GitHub.

### Plan
- Gikk gjennom filene i roten, `.gitignore`, nøkler i filene og i historikken, store filer, CI og branchene.
- Kontrollerte at hver branch hadde 0 commits som ikke var i main, før den ble slettet.

### Resultat
- Ingen ekte nøkler (bare en falsk testnøkkel i `ki/tests_maal_ki_kvalitet.py`), CI er grønn, og det ligger ingen søppelfiler i repoet.
- Ni branches som var merget, er slettet på GitHub: brukervilkar, fix-logg-inn-synlig, refleksjon-martin-kap5, story-5-3, story-6-1 til 6-5. Bare `main` står igjen.
- `architecture/technology.md` (Pytagoras, lagt inn av faglærer) er beholdt.

### Åpne punkter
- Ingen nye.
