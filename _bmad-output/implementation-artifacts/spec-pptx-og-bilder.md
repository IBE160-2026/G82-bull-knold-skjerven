---
title: 'Notater som PowerPoint (PPTX) og bilder (JPG og PNG)'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: '415489ec6138e733fb3c23555399297e705890ca'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Mange forelesninger deles som PowerPoint, og mange studenter tar bilde av tavla eller av egne håndskrevne notater. I dag må de eksportere til PDF først. PRD-en har «PPTX og bilder» under videre arbeid.

**Approach:**
- Et notat kan også være en PPTX-fil eller et bilde (JPG, JPEG eller PNG), både ved vanlig opplasting og inne i en ZIP.
- Fra PPTX hentes teksten ut og sendes som tekst, som DOCX og TXT.
- Et bilde sendes til modellen som bilde, så den kan lese håndskrift, tavlebilder og skjermbilder av lysbilder.
- Både quiz (`generer`) og sammendrag (`oppsummer`) bruker det nye innholdet.

**Beslutninger (Magnus 6.12):**
- **PPTX:** Teksten hentes med `python-pptx`: tittel, tekstbokser, tabeller og notater for foredragsholderen, i rekkefølgen til lysbildene, med overskriften «Lysbilde N». Bilder inne i lysbildene sendes ikke, og det står på opplastingssiden og i EXPERIENCE.md. En PPTX uten tekst gir «for lite innhold». Gamle `.ppt` støttes ikke.
- **Bilder:** sendes som bildeblokk (base64). Bildet skaleres ned med Pillow, så den lengste siden er høyst 1568 px, og kodes på nytt: JPEG med kvalitet 85, eller PNG når bildet har gjennomsiktighet. Den kodete fila holdes godt under API-grensen. Et bilde som ikke kan dekodes, avvises (`format`). Innholdet sjekkes, ikke bare endelsen.
- **Grenser og navn:** 50 MB per fil, som for andre notater. Navnet kommer fra filnavnet som i dag.
- **Testmodus (AD-12):** API-et kalles aldri. En ukjent fil gir standarddokumentet med `forhandslagret=True`, også for de nye typene. Det lokale sammendraget bruker teksten fra PPTX, og et bilde gir et kort merket sammendrag.
- **Avhengigheter:** `python-pptx` og `Pillow` legges til med `uv add` og øvre grense, og står i Stack-tabellen.

## Boundaries & Constraints

**Always:**
- **Samme vei:** De nye filene går gjennom `valider_fil` og `last_opp`, også fra ZIP (AD-1). Ingen egen vei til `Notat`.
- **Ekte innhold:** PPTX må være en ZIP med `ppt/presentation.xml` som `python-pptx` kan åpne. Et bilde må kunne åpnes og dekodes av Pillow som JPEG eller PNG. Et bilde med svært mange piksler avvises (zip-bombe for bilder).
- **Filinnhold** logges aldri og havner aldri i feilmeldinger (AD-11).
- **Prompt:** Systemprompten og oppgaveteksten er uendret, så `PROMPT_VERSJON` og mock-svarene står som de er.
- **Dokumentene:** PRD (FR-8, FR-9, videre arbeid), arkitekturen (AD-11, AD-12, AD-14, Stack, memlog) og EXPERIENCE.md oppdateres i samme endring.

**Never:**
- Ingen OCR eller tekstuttrekk fra bilder lokalt.
- Ingen bilder fra inne i PPTX sendes til modellen.
- Ingen støtte for `.ppt`, HEIC, GIF eller WebP.
- Ingen endring av prompten eller skjemaene.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| PPTX | 3 lysbilder med tittel, punkter, tabell og notater | Notat «forelesning», `filtype=pptx`. Modellen får tekst med «Lysbilde 1» … «Lysbilde 3», tabellcellene og notatene | N/A |
| PPTX uten tekst | Bare bilder i lysbildene | Lastes opp | Generering og sammendrag gir «for lite innhold» |
| Bilde | `tavle.jpg`, 4000 × 3000 px | Notat «tavle», `filtype=jpg`. Modellen får en bildeblokk, JPEG, 1568 × 1176 px | N/A |
| PNG med gjennomsiktighet | `skisse.png` med alfakanal | Sendes som PNG og beholder gjennomsiktigheten | N/A |
| Falskt bilde | `notat.png` som egentlig er tekst | Ingenting lagres | «Formatet støttes ikke. …» |
| Ødelagt bilde | Avkuttet JPEG | Ingenting lagres | «Formatet støttes ikke. …» |
| Falsk PPTX | `lysbilder.pptx` som er en DOCX eller tilfeldige bytes | Ingenting lagres | «Formatet støttes ikke. …» |
| `.ppt` | Gammel PowerPoint | Ingenting lagres | «Formatet støttes ikke. …» |
| ZIP | `a.pptx`, `b.png`, `c.ppt` | 2 notater og 2 quizer. «Hoppet over: c.ppt (formatet støttes ikke)» | N/A |
| Testmodus | Bilde eller PPTX | Standard mock-quiz merket forhåndslaget. Sammendrag: tekst fra PPTX, eller «Testmodus: bildet har ingen tekst å lage et lokalt sammendrag fra.» for et bilde | Ingen API-kall |

</frozen-after-approval>

## Code Map

- `studier/models.py` -- `Filtype` (`max_length=4`, holder `pptx`). Nye valg gir en migrering.
- `studier/services/notater.py` -- `ENDELSER` og `valider_fil`. Sjekker innholdet per type.
- `studier/services/zip.py` -- bruker `ENDELSER` og `valider_fil`, så nye typer følger med. Kommentaren om ødelagte filer.
- `ki/fil.py` -- `les_fil`, `Innhold` og `TYPER`. Her kommer PPTX-tekst og nedskalering av bilder.
- `ki/generering.py` -- `notat_blokk` (brukes av `_innhold_blokker` og `oppsummer`). Gir bildeblokk for bilder.
- `ki/oppsummering.py` -- `oppsummer` og `lokalt_sammendrag` i testmodus.
- `farequiz/feilmeldinger.py` -- `FIL_FEIL_FORMAT` og `ZIP_INGEN_GYLDIGE` lister formatene.
- `templates/studier/last_opp.html`, `static/js/opplasting.js`, `templates/kontoer/logg_inn.html` -- `accept`, hjelpetekst og endelser.
- `prd.md`, `ARCHITECTURE-SPINE.md` + `.memlog.md`, `EXPERIENCE.md`, `README.md` -- dokumentene.

## Tasks & Acceptance

**Execution:**
- [x] `pyproject.toml`, `uv.lock`, `requirements.txt` -- `uv add "python-pptx>=1,<2" "pillow>=12,<13"` og eksporter `requirements.txt` med de samme flaggene
- [x] `studier/models.py` + migrering -- `Filtype.PPTX`, `JPG` og `PNG`
- [x] `studier/services/notater.py` -- `ENDELSER` med `.pptx`, `.jpg`, `.jpeg` og `.png`. `valider_fil` sjekker PPTX og bilder på innholdet
- [x] `ki/fil.py` -- `les_fil` for PPTX (tekst) og bilder (nedskalert, kodet på nytt, `media_type` i `Innhold`)
- [x] `ki/generering.py` -- `notat_blokk` gir `image`-blokk for bilder
- [x] `ki/oppsummering.py` -- merket lokalt sammendrag for bilder i testmodus
- [x] `farequiz/feilmeldinger.py`, maler og `opplasting.js` -- formatene, `accept` og hjelpeteksten med at bilder i PPTX ikke leses
- [ ] Tester -- hver rad i matrisen, `les_fil` (PPTX med tabeller og notater, bilder med nedskalering, gjennomsiktighet og ødelagt bilde), forespørselen for tekst og bilde i `generer` og `oppsummer`, `valider_fil` for ekte og falskt innhold, ZIP og testmodus. Testfilene lages i koden
- [x] `prd.md`, `ARCHITECTURE-SPINE.md` (+ memlog), `EXPERIENCE.md`, `README.md` -- FR-8, FR-9, videre arbeid, AD-11, AD-12, AD-14, Stack, S6 og feiltekstene

**Acceptance Criteria:**
- Given en PPTX og et JPG-bilde, when brukeren laster dem opp og lager quiz og sammendrag i testmodus, then får begge et notat, en quiz og et sammendrag uten API-kall.
- Given et bilde, when `generer` eller `oppsummer` kalles mot modellen, then er første blokk `{"type": "image", "source": {"type": "base64", ...}}` med høyst 1568 px på lengste side.
- Given full testsuite og `--tag nettleser`, when de kjøres, then er alt grønt.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run python manage.py test --tag nettleser` -- expected: alle OK
- `uv run python manage.py makemigrations --check --dry-run` -- expected: ingen endringer
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- **Avhengigheter:** `python-pptx` 1.0.2 (tar med `xlsxwriter` som indirekte avhengighet) og `pillow` 12.3.0. `requirements.txt` er eksportert med `uv export --no-hashes --frozen --no-dev -o requirements.txt`.
- **Migrering:** `0006_filtype_pptx_og_bilder` endrer bare `choices`. `max_length=4` holder for `pptx`. `.jpeg` lagres som `jpg`, og fila heter `notat.jpg`.
- **`Innhold.media_type`:** nytt felt med standard `""`, så alle eksisterende kall med tre argumenter virker. `notat_blokk` ser på `media_type` for bilder, og bytes uten `media_type` er fortsatt en hel PDF.
- **Bildegrensen:** Den kodete fila holdes under 3 MB (`MAKS_BILDE`), så base64 blir høyst 4 MB. Er den større, skaleres bildet ned med 25 % om gangen. Bildet snus etter EXIF først, så mobilbilder ikke kommer liggende.
- **Gjennomsiktighet:** PNG brukes bare når minst én piksel faktisk er gjennomsiktig. Et skjermbilde med helt dekkende alfakanal sendes som JPEG.
- **Bildebombe:** `ki.bilde_ok` avviser bilder over 80 millioner piksler før dekoding (Pillow advarer over omtrent 89 millioner). `valider_fil` bruker `ki.bilde_ok`, så grensen står ett sted.
- **PPTX uten tekst:** godtas ved opplasting og gir `for_lite_innhold` ved generering og sammendrag, slik beslutningen sier. Det er ulikt DOCX, der tom tekst gir «Filen er tom» ved opplasting.
- **Lysbilder uten tekst** får ingen overskrift, men nummereringen følger lysbildet (for eksempel «Lysbilde 1» og «Lysbilde 3»).
- **Feilkoder i `les_fil`:** et ødelagt bilde eller en ødelagt PPTX gir `api_feil`, som en ødelagt DOCX. Det skjer bare hvis fila er endret etter opplasting, fordi `valider_fil` sjekker innholdet.
- **Prompten** er uendret. `PROMPT_VERSJON`, `OPPSUMMERING_VERSJON` og mock-svarene står som de er.
- **Testmodus:** Teksten for et bilde er `TESTMODUS_BILDE` («Testmodus: notatet er et bilde, og det har ingen tekst å lage et lokalt sammendrag fra. Med KI leser modellen bildet.»).
- **Eksisterende tester:** `lysbilder.pptx` og `bilde.png` var eksempler på feil format i `test_last_opp` og `test_zip`. De er byttet til `lysbilder.ppt` og `bilde.gif`.
- **Andre tekster:** `FIL_FEIL_FORMAT`, `ZIP_INGEN_GYLDIGE`, innloggingssiden og README lister de nye formatene.
- **Nye tester:** `ki/tests_pptx_og_bilder.py` (24), `studier/tests/test_pptx_og_bilder.py` (9) og nettlesertesten `test_s6_bilde_og_pptx_godtas_i_nettleseren` i `farequiz/tests_axe.py`.
- **Verifisering:** `manage.py test` 878 OK, `--tag nettleser` 68 OK (1 hoppet over, designbildene), `makemigrations --check` uten endringer, ruff check og format grønt. CSS er ikke bygget på nytt, fordi ingen nye Tailwind-klasser er lagt til.

- **Rettelser etter gjennomgang:**
  - MPO (JPEG fra mobilkamera) godtas, og bare det første bildet brukes.
  - 16-bits bilder skaleres til 8 bit. En fargenøkkel (tRNS) regnes som gjennomsiktighet. Det er tester for I;16, CMYK, LA og tRNS.
  - Bildet dekodes én gang, og en JPEG dekodes i redusert størrelse med `draft`.
  - Lesefeil for PPTX og bilder gir `format`, ikke `api_feil`. Et bilde som er for stort også ved 200 px, gir `for_stor` med teksten `BILDE_FOR_STOR`, som velges etter `notat.filtype` i `generering_feilet` og `sammendrag_feilet`.
  - Hver figur i en PPTX leses for seg, og en figur som feiler, hoppes over. `ki.pptx_ok` kjører hele uttrekket i `valider_fil` og avviser en PPTX over 500 MB utpakket.
  - Hjelpeteksten nevner at diagrammer og SmartArt ikke tas med, og at bilder fra iPhone må være JPEG. `accept` har også `image/jpeg,image/png`.
  - Testfilene lages i `ki/filfabrikk.py`, og støyen har fast frø.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (12 funn), Edge Case Hunter (9) og Verification Gap (1 hull, 1 annet funn).

- **BH1 og EC1, mobil-JPEG åpnes som MPO og avvises:** high, patch.
- **BH4, EC2 og EC3, 16-bit, CMYK, LA og tRNS-gjennomsiktighet:** medium, patch.
- **EC4, `shape_type` gir `NotImplementedError`:** medium, patch. EC7 og BH6 (SmartArt og diagrammer forsvinner): low, patch (begrensningen er dokumentert).
- **EC5 og EC6, `_er_pptx` godtar filer som feiler senere, og PPTX som zip-bombe:** medium, patch.
- **BH2, lokale lesefeil gir `api_feil`:** low, patch (`format`).
- **BH3, minne og to dekodinger av samme bilde:** medium, patch (`draft` og én dekoding).
- **BH12, `for_stor` med en melding som ikke passer for bilder:** low, patch, med tester for grensen der nedskaleringen gir opp.
- **BH5, HEIC fra iPhone:** low, patch (`accept` med MIME-typer og hjelpetekst).
- **BH7, `assert` utenfor `subTest`:** low, patch.
- **BH8, testmoduler importerer hverandre:** low, patch (`ki/testfiler.py`).
- **BH9, tilfeldige data i testen:** low, patch (fast frø).
- **BH10, testene av grensene ved nedskalering:** patch, se BH12.
- **BH11, avhengighetene i `requirements.txt`:** patch (sjekk og eksport).
- **VG1, JPG og JPEG er ikke testet gjennom `opplasting.js`:** patch.
- **VG-annet, `les_fil` kjøres to ganger per jobb:** defer. Samme mønster som det utsatte punktet om PDF over 20 MB.

