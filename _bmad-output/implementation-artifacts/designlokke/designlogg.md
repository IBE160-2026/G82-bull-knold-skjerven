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
