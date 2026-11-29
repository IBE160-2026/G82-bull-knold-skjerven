# Testtilbakemeldinger: Martin Skjerven

Slik fører du funn: se [README.md](README.md). ID-er: `MAR-01`, `MAR-02` …

## Testøkter

| Dato | Hva ble testet | Enhet, OS og nettleser | Modus (testmodus / ekte modell) |
|---|---|---|---|
| 29.11.2026 | Innlogging og kjerneflyten med testbrukeren, etter oppsett fra README | PC, Windows, nettleser: | ekte modell oppsatt, men ingen ny generering |

## Oversikt

| ID | Type | Skjermbilde | Kort beskrivelse | Alvorlighet | Status |
|---|---|---|---|---|---|
| MAR-01 | forbedring | S1 | Innloggingsskjemaet ligger nederst på siden og er vanskelig å finne | alvorlig | åpen (PR #18 venter på merge) |

## Funn

<!-- Kopier blokken under for hvert nye funn, og fyll ut. -->

### MAR-01: innloggingsskjemaet er vanskelig å finne

- **Type:** forbedring
- **Skjermbilde:** S1
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows
- **Steg for å gjenskape:**
  1. Åpne `/logg-inn/` i nettleseren.
  2. Se etter feltene for e-post og passord.
- **Forventet:** Skjemaet for å logge inn er det første man ser, med tydelige felt og knapp.
- **Faktisk:** Skjemaet ligger nederst på siden, under hero-teksten, tre flashcards og informasjonskortene. Feltene har lite stil, og det var vanskelig å se hvor man skal skrive brukernavn og passord.
- **Forslag:** Flytt skjemaet øverst, med tydeligere felt og knapp. Det er gjort i PR #18 (`fix-logg-inn-synlig`), som ikke er merget ennå.
- **Skjermbilde eller lenke:** https://github.com/IBE160-2026/G82-bull-knold-skjerven/pull/18
- **Status:** åpen (PR #18 venter på merge)
