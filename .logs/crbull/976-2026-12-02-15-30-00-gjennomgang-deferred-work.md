# Gjennomgang av deferred-work.md

## 2026-12-02 kl. 15:30 — crbull

### Oppgave
Gå gjennom det utsatte arbeidet i `deferred-work.md` og sortere hva som er løst, hva som bør rettes før 15.12, og hva som kan stå som kjent begrensning med begrunnelse. Sensor leser dokumentasjonen.

### Plan
- Sjekke hvert av de 19 punktene mot koden og testene på `main` (`d74d358`).
- Legge til `resolved:` med kode og test, eller `status:` med hva som gjenstår og hvorfor.
- Legge en oversikt øverst i [deferred-work.md](../../_bmad-output/implementation-artifacts/deferred-work.md).

### Resultat
- **12 løst**, 8 av dem i senere stories uten at listen var oppdatert:
  - fil uten rad ved sletting: `last_opp` med `select_for_update` og `_slett_fil`
  - leverte økter i flyten (`steg`, S9 og S10, test med `OktErLevert`)
  - kildesjekken for `registrer_svar` (`test_levering.py`)
  - «Ta på nytt» skjult for øving (`test_oving_resultat.py`) og «Fortsett» på S11 (`test_fortsette.py`)
  - sekundærknappene (gruppas DESIGN.md er endret i designløkka)
  - JavaScript-flytene på S6 og S8 (dekket av `tests_axe.py` i Chromium)
- **2 må gruppa bestemme:** løftene i personvernerklæringen, og «brukervilkår» på S1b uten egen side.
- **4 kjente begrensninger** med begrunnelse: `--parallel`, Tailwind-binæren, S16 uten filer og tellingen etter `nullstilt` på S11.
- **1 ikke avgjort:** uv-versjonen i CI. Krever en titt i GitHub Actions.
- Ingen kode er endret. Ingen av punktene bør rettes i koden før 15.12. Det viktigste er tekstene i personvernerklæringen, og dem bestemmer gruppa.
- En plassholder (`resolved: TODO-CI`) kom inn ved en feil og ble rettet til `status: ikke avgjort` før commit.
- Punktet om grå sekundærknapper (25.11) er lukket i `issues.md`.

### Åpne punkter
- Gruppa bestemmer teksten i personvernerklæringen (løftene, kontaktpersonen) og ordet «brukervilkår» på S1b.
- Sjekk i GitHub Actions at alle stegene er grønne på `main`, også «requirements.txt er i takt» og «Seed på tom database».

## 2026-12-02 kl. 16:00 — crbull

### Oppgave
Sjekke CI på `main` etter dagens push, nå som `gh` er logget inn.

### Plan
- `gh auth login --web` startet fra økta. Christian godkjente koden i nettleseren.
- `gh run list` og `gh run view` for stegene i siste kjøring og i en rød kjøring.

### Resultat
- Siste kjøring (46895396284, `5cbc9c5`) er grønn i alle stegene: «requirements.txt er i takt», migreringer, ruff check og format, 641 tester, axe i Chromium og «Seed på tom database».
- CI var rød fra 29.11 kl. 20:49 («Logg: samlet-feedback» var siste grønne) til 2.12 kl. 14:23. Alle de røde kjøringene feilet på `Ruff check`. Ruff-rettingen i `a72d1b9` løste det, og de tre kjøringene etter den er grønne.
- `deferred-work.md`: uv-versjonen i CI er satt til løst, så det er 13 løste punkter og ingen uavgjorte.
- To punkter om CI i `issues.md` er lukket.

### Åpne punkter
Ingen nye.
