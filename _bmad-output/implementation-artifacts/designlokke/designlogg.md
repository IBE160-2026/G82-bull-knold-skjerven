# Designløkka

Løkka fra D1 i [test_feedback_samlet.md](../manuell-test/test_feedback_samlet.md), etter forslaget i Magnus' logg [designlokke-og-pr-18](../../../.logs/magnusgjerstad/976-2026-11-29-19-36-27-designlokke-og-pr-18.md). Christian godkjenner forslagene for hver skjermgruppe før de gjøres.

## Rammer

- UU-gulvet holder: axe (`manage.py test --tag nettleser`), 320 px, 200 % zoom, 44 px trykkflate, `prefers-reduced-motion` og statusmeldinger.
- Kontrast minst 4,5:1 for tekst.
- Ingen endring i funksjon, datamodell eller URL-er.
- Alle tester er grønne.
- Stopp når alle sidene i gruppa har minst 4 på alle punktene og rammene holder, eller etter 5 runder.

## Fremgangsmåte

1. Bilder av alle tilstandene i fire størrelser: `DESIGNBILDER=<mappe> uv run python manage.py test farequiz.tests_designbilder --tag nettleser` (PC 1366×768, mobil 390×844, smal 320×640, 200 % zoom). `sjekk.json` sier om noe ruller sidelengs eller stikker ut av skjermen.
2. Poeng 1–5 på seks punkter: **hierarki**, **lesbarhet**, **knapper og felt** (ser de ut som det de er), **plass** (uten unødvendig rulling), **riktig info** (på riktig side) og **konsistens** (likt med resten av appen).
3. Forslag til Christian, endring, tester og nye bilder.

## Gruppe 1: innlogging, registrering, vilkår og personvern (S1, S2, S1b, S15)

**Runde 1 (1.12.2026).** Ingen side ruller sidelengs. S2, S1b og S15 hadde aldri fått stil: malene fra story 1.2 hadde ingen klasser, og Tailwind nullstiller nettleserens stil, så feltene på S2 var usynlige.

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S1 Logg inn | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S2 Registrer deg | 1 | 2 | 1 | 4 | 3 | 1 | 2,0 |
| S1b Vilkår | 1 | 2 | 1 | 4 | 4 | 1 | 2,2 |
| S15 Personvern | 1 | 2 | 2 | 3 | 4 | 1 | 2,2 |

**Endringer (godkjent av Christian):**
- S2: samme kort, felt og knapp som S1. Hjelpetekst under hvert felt, feil i rød ramme øverst i kortet.
- S1b: et kort med de fire punktene som liste og en brun knapp. Den er en vanlig side og ikke en modal. **Avvik fra EXPERIENCE.md** (S1b som modal med fokusfelle), fordi en modal er en endring i funksjon. Føres inn når EXPERIENCE.md oppdateres.
- S15: teksten i et kort, med overskrifter, punktlister og synlige lenker. «Tilbake til innlogging» er en hvit knapp. Teksten er uendret.
- S1: den doble lenken til personvernerklæringen under kortene er fjernet. Den står i bunnteksten.
- Ny klasse `.tekst` i `static/css/input.css` for lengre tekst uten klasser på hvert element.

**Runde 2.** Ingen rulling eller elementer utenfor. axe 45 OK, 635 tester OK. Bilder før og etter (mobil) i [bilder/gruppe1](bilder/gruppe1/).

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S1 Logg inn | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S2 Registrer deg | 4 | 5 | 5 | 5 | 4 | 5 | 4,7 |
| S1b Vilkår | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S15 Personvern | 4 | 4 | 4 | 4 | 4 | 4 | 4,0 |

Alle har minst 4, og gruppa er ferdig.

**Utenfor løkka:** personvernerklæringen har kontaktperson «Ola Normann, ola@normann.no». Det ser ut som en plassholder og må byttes til en ekte kontakt i gruppa før levering. Teksten er ikke endret.

## Gruppe 2: oversikt, emne, slett emne og nytt emne (S3, S4, S13, S16)

**Runde 1 (1.12.2026).** Ingen side ruller sidelengs. Sidene med innhold var allerede gode etter SAM-02..SAM-11. Det som trakk ned, var de tomme tilstandene, som bare var en linje tekst rett på bakgrunnen, og at S13 og S16 ikke lignet resten av skjemaene.

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S3 Oversikt (testbruker) | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S3 Oversikt (ny bruker) | 3 | 4 | 4 | 5 | 3 | 3 | 3,7 |
| S4 Emne med notater | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S4 Emne uten notater | 4 | 4 | 5 | 5 | 3 | 3 | 4,0 |
| S13 Slett emne | 4 | 4 | 5 | 5 | 4 | 3 | 4,2 |
| S16 Nytt emne | 4 | 4 | 4 | 5 | 4 | 3 | 4,0 |

**Endringer (godkjent av Christian):** Endringene ble laget på en egen gren og vurdert i appen før de ble lagt inn i `main`.
- S16: skjemaet står i et kort, som innlogging og registrering, og feltet går over hele bredden.
- S13: advarselen og knappene står i et kort med rød kant til venstre.
- S3 og S4: «Ingen emner ennå» og «Ingen notater ennå» står i et lyst kort, med en setning om hva man gjør videre.

**Runde 2.** Ingen rulling eller elementer utenfor. axe 45 OK, 635 tester OK. Bilder før og etter i [bilder/gruppe2](bilder/gruppe2/).

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S3 Oversikt (testbruker) | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S3 Oversikt (ny bruker) | 4 | 4 | 4 | 5 | 4 | 4 | 4,2 |
| S4 Emne med notater | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S4 Emne uten notater | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |
| S13 Slett emne | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |
| S16 Nytt emne | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |

Alle har minst 4, og gruppa er ferdig.

## Gruppe 3: opplasting, generering og notatsiden (S5–S8)

**Runde 1 (1.12.2026).** Ingen side ruller sidelengs. S7 uten quiz hadde skjemaet nederst, under to tomme kort, selv om EXPERIENCE.md («Notat uten quiz») og kommentaren i malen sier at det skal stå øverst. Skjemaene på S6 og S7 og den tomme historikken sto rett på bakgrunnen, mens resten av siden står i kort.

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S5 Bekreft opplasting | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |
| S6 Last opp (tom og med feil) | 4 | 4 | 4 | 5 | 4 | 3 | 4,0 |
| S6b Opplasting pågår | 4 | 4 | 4 | 5 | 4 | 3 | 4,0 |
| S7 Notat uten quiz | 3 | 4 | 4 | 3 | 3 | 3 | 3,3 |
| S7 Notat med quizer | 4 | 4 | 4 | 4 | 4 | 3 | 3,8 |
| S8 Lager quiz | 4 | 4 | 4 | 5 | 4 | 4 | 4,2 |
| S8 Feil (tidsavbrudd, format, server) | 4 | 4 | 4 | 5 | 4 | 3 | 4,0 |

**Endringer (godkjent av Christian):** Endringene ble laget på en egen gren og vurdert i appen før de ble lagt inn i `main`.
- S7: «Lag ny quiz» står i et kort (ny mal `_ny_quiz.html`). Feltet og «Lag quiz» går over hele bredden på mobil, som de andre knappene på siden.
- S7 uten quiz: kortet står øverst, rett under tittelen, med «Lag en quiz for å komme i gang» inne i kortet. Den tomme historikken står i et lyst kort.
- S6: skjemaet står i et kort, som «Nytt emne». Rekkefølgen fra SAM-05 er den samme.
- S8 feil: «Tilbake til notatet» er en hvit knapp ved siden av «Prøv igjen».
- Den låste «Lag quiz» på S8 er beholdt, fordi EXPERIENCE.md krever den (FR-14).

**Runde 2.** Ingen rulling eller elementer utenfor. axe 45 OK, 635 tester OK. Bilder før og etter (mobil) i [bilder/gruppe3](bilder/gruppe3/).

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S5 Bekreft opplasting | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |
| S6 Last opp (tom og med feil) | 4 | 4 | 4 | 5 | 4 | 4 | 4,2 |
| S6b Opplasting pågår | 4 | 4 | 4 | 5 | 4 | 4 | 4,2 |
| S7 Notat uten quiz | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S7 Notat med quizer | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S8 Lager quiz | 4 | 4 | 4 | 5 | 4 | 4 | 4,2 |
| S8 Feil (tidsavbrudd, format, server) | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |

Alle har minst 4, og gruppa er ferdig.

## Gruppe 4: spørsmål, Se over og lever, resultat, øving og Meld som feil (S9–S12)

**Runde 1 (1.12.2026).** Ingen side ruller sidelengs. Spørsmålssidene (S9, S12) var allerede gode. På resultatsidene sto alle svarene rett på kartbakgrunnen og fløt sammen, og poengsummen sto ikke i et kort. På S10 så besvarte og ubesvarte spørsmål ulike ut (lenke og boks). «Meld som feil» manglet advarselskortet som S13 fikk i gruppe 2.

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S9 Spørsmål | 5 | 4 | 5 | 4 | 4 | 4 | 4,3 |
| S9 Svaret ble ikke lagret | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S10 Se over og lever | 4 | 4 | 3 | 3 | 4 | 3 | 3,5 |
| S11 Resultat | 3 | 3 | 4 | 3 | 4 | 3 | 3,3 |
| S12 Spørsmål (øving) | 5 | 4 | 5 | 4 | 4 | 4 | 4,3 |
| S12 Resultat (øving) | 3 | 3 | 4 | 3 | 4 | 3 | 3,3 |
| Meld som feil | 4 | 4 | 5 | 5 | 4 | 3 | 4,2 |

**Endringer (godkjent av Christian):** Endringene ble laget på en egen gren og vurdert i appen før de ble lagt inn i `main`.
- S11 og S12 resultat: poengsummen står i et kort, og hvert svar i sitt eget kort. Feil svar har rød kant til venstre, og lærte spørsmål på S12 grønn. Teksten og knappene er uendret.
- S10: lista står i et kort, og alle radene er like bokser (✓ med nøytral kant, ! med rød kant). Fra md står de i to kolonner.
- Meld som feil: advarselen og knappene står i et kort med rød kant til venstre, som S13.

**Runde 2.** Ingen rulling eller elementer utenfor. axe 45 OK, 635 tester OK. Bilder før og etter (mobil) i [bilder/gruppe4](bilder/gruppe4/).

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| S9 Spørsmål | 5 | 4 | 5 | 4 | 4 | 4 | 4,3 |
| S9 Svaret ble ikke lagret | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S10 Se over og lever | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| S11 Resultat | 4 | 5 | 4 | 4 | 4 | 4 | 4,2 |
| S12 Spørsmål (øving) | 5 | 4 | 5 | 4 | 4 | 4 | 4,3 |
| S12 Resultat (øving) | 4 | 5 | 4 | 4 | 4 | 4 | 4,2 |
| Meld som feil | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |

Plass på S11 og S12 er satt til 4: kortene gjør siden noe lengre, men hvert svar er lettere å skille fra det neste. Alle har minst 4, og gruppa er ferdig.

## Gruppe 5: toppfeltet, menyen og Fant ikke siden (S14)

**Runde 1 (1.12.2026).** Ingen side ruller sidelengs, heller ikke med menyen åpen på 320 px. På S14 hadde lenken «Gå til Oversikt» ingen stil og så ut som vanlig tekst. Menyen viste ikke hvilken side man står på.

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| Toppfeltet (320 px til PC) | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| Menyen åpen | 4 | 4 | 4 | 4 | 3 | 4 | 3,8 |
| S14 Fant ikke siden | 3 | 4 | 2 | 4 | 3 | 2 | 3,0 |

**Endringer (godkjent av Christian):** Endringene ble laget på en egen gren og vurdert i appen før de ble lagt inn i `main`.
- S14: overskriften, teksten «Sjekk adressen, eller gå tilbake til Oversikt.» og en brun knapp «Gå til Oversikt» i et kort. Teksten sier ikke om siden eller dataene finnes (FR-3).
- Menyen: siden man står på (Oversikt, Nytt emne eller Personvernerklæring) har brun kant til venstre, lys bakgrunn og `aria-current="page"`. Nye tester i `studier/tests/test_meny.py`.

**Runde 2.** Ingen rulling eller elementer utenfor. axe 45 OK, 638 tester OK. Bilder før og etter (mobil) i [bilder/gruppe5](bilder/gruppe5/).

| Side | Hierarki | Lesbarhet | Knapper og felt | Plass | Riktig info | Konsistens | Snitt |
|---|---|---|---|---|---|---|---|
| Toppfeltet (320 px til PC) | 4 | 4 | 5 | 4 | 4 | 4 | 4,2 |
| Menyen åpen | 4 | 4 | 4 | 4 | 4 | 4 | 4,0 |
| S14 Fant ikke siden | 4 | 4 | 5 | 5 | 4 | 4 | 4,3 |

Alle har minst 4, og gruppa er ferdig.

## Løkka er ferdig

Alle fem gruppene er gått gjennom, og alle sidene har minst 4 på alle punktene etter én endringsrunde per gruppe. DESIGN.md og EXPERIENCE.md er oppdatert 1.12.2026 med de nye komponentene (skjemakort, tomt kort, advarselskort, svarkort, menymarkering og `.tekst`) og med avviket for S1b, som er en vanlig side og ikke en modal.

**Åpent:** kontaktpersonen i personvernerklæringen («Ola Normann») må byttes før levering, og Martin bør sjekke de nye kortene med VoiceOver sammen med MAR-04 til MAR-08.
