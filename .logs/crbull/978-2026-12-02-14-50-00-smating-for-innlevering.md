# Småting før innlevering

## 2026-12-02 kl. 14:50 — crbull

### Oppgave
Rydde opp i småting før innleveringen 15.12, og starte appen lokalt så Christian kan se den.

### Plan
- `migrate`, `seed_testdata` og `runserver` på `127.0.0.1:8000` i arbeidsmappa. `.env` har tom nøkkel og `TESTMODUS=1`, så det koster ingenting.
- Personvernerklæringen: kontaktpersonen og plassholderlenkene.
- S11: knapperaden som ikke står på linje på 360 px (fra [uu-etterkontroll-6-3](979-2026-12-02-14-15-00-uu-etterkontroll-6-3.md)).
- README: hint om lange stier på Windows (fra [klonetest-6-2-windows](980-2026-12-02-13-40-00-klonetest-6-2-windows.md)).

### Resultat
- Appen kjører på http://127.0.0.1:8000 med testbrukeren `sensor@farequiz.no` / `sensor123`.
- **Kontaktperson:** Christian valgte å vente. «Ola Normann, ola@normann.no» står fortsatt tre steder i `templates/kontoer/personvern.html`.
- **`d10b7f5`:**
  - Lenkene i personvernerklæringen går nå til Anthropic Privacy Center for kommersielle kunder (`privacy.claude.com/en/collections/10663361-commercial-customers`), artikkelen om DPA og SCC og `trust.anthropic.com`. Adressene ble slått opp og sjekket i dag. `privacy.anthropic.com` sender videre til `privacy.claude.com`.
  - S11/S12: `items-end` er fjernet fra knapperaden, og testen i `test_levering.py` er endret tilsvarende. Sjekket på 360 px: «Tilbake til notatet» og «Avslutt» er begge 64 px høye og står på samme linje.
  - README: et avsnitt om «Filename too long» under «Kom i gang», med kort sti eller `core.longpaths` som løsning. Mappa for arkitekturen er ikke gitt nytt navn, fordi mange dokumenter lenker til den.
- **`a72d1b9`:** `ruff format --check` feilet på 20 filer, og `ruff check` på en ubrukt variabel og en ubrukt import. Begge feilene fantes på `main` før økta, så CI-stegene for ruff har trolig vært røde. Filene er formatert, og de to navnene er fjernet. Bare formatering, ingen endret oppførsel.
- 641 tester OK. ruff check og ruff format --check er grønne.
- `deferred-work.md`: punktet om plassholderlenkene har fått en `resolved:`-linje.

### Åpne punkter
- Bytt «Ola Normann, ola@normann.no» i personvernerklæringen til en ekte kontakt når gruppa har bestemt det (står fra før, 1.12).
- Personvernerklæringen lover fortsatt kontosletting, varsel per e-post og automatisk sletting av feilmeldinger, som v1 ikke gjør (`deferred-work.md`, 1.2). Gruppa (Martin) avgjør om teksten skal endres.
