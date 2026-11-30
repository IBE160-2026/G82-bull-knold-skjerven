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
| MAR-02 | feil | S1 | På `main` har feltene for e-post og passord ingen ramme eller bakgrunn, så de er nesten usynlige | alvorlig | åpen (rettes med PR #18) |
| MAR-03 | observasjon | S3, toppfeltet | VoiceOver leser «brukte link» på «Tilbake», «Oversikt» og «FåreQuiz», fordi nettleseren har besøkt lenkene | kosmetisk | åpent punkt (nettleserens standard; gruppa velger om det skal endres) |
| MAR-04 | feil | S9 | VoiceOver leser quizens navn, men ikke spørsmålsteksten. Svaralternativene leses opp | alvorlig | rettet (`a04bed1`) |
| MAR-05 | observasjon | S8 | I testmodus går S8 så fort at det er vanskelig å følge stegene med VoiceOver | mindre | rettet (`a9c27bd`) |
| MAR-06 | feil | S11 | Poengsummen («6 av 10 riktige») leses ikke opp når siden åpnes, bare når man markerer den | alvorlig | rettet (`a04bed1`) |
| MAR-07 | feil | S1 | Feilmeldingen «Feil e-post eller passord» leses ikke opp med VoiceOver ved feil innlogging | alvorlig | rettet (`a04bed1`) |
| MAR-08 | feil | S9 | KI-merket «Laget av KI» leses ikke før spørsmålet. Man må trykke på det for å høre det | alvorlig | rettet (`a04bed1`) |
| MAR-09 | feil | S16 | Menyen er kuttet til venstre på 320 px når «Tilbake» står ved siden av «Meny» | alvorlig | rettet (`a04bed1`) |
| MAR-10 | feil | S12 | Ved 200 % zoom går «Tilbake» utenfor høyre kant, og Meny-listen kuttes | alvorlig | rettet (`a04bed1`) |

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

### MAR-02: felter for e-post og passord er nesten usynlige på main

- **Type:** feil
- **Skjermbilde:** S1
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows, testmodus
- **Steg for å gjenskape:**
  1. Bytt til `main` og start serveren.
  2. Åpne `/logg-inn/`.
  3. Se etter feltene for e-post og passord.
- **Forventet:** Feltene har en tydelig ramme, slik at man ser hvor man skal skrive.
- **Faktisk:** Feltene har ingen ramme eller bakgrunn. Etiketten «E-post» og «Passord» står over tomt rom, og det er vanskelig å se hvor man skal skrive.
- **Forslag:** Gi feltene og knappen egne klasser, slik PR #18 gjør.
- **Skjermbilde eller lenke:** https://github.com/IBE160-2026/G82-bull-knold-skjerven/pull/18
- **Status:** åpen (rettes med PR #18)

### MAR-03: VoiceOver sier «brukte link» på noen lenker

- **Type:** observasjon
- **Skjermbilde:** S3 og toppfeltet
- **Alvorlighet:** kosmetisk
- **Dato og enhet:** 29.11.2026, Mac med VoiceOver
- **Steg for å gjenskape:**
  1. Slå på VoiceOver med Cmd+F5.
  2. Besøk en side, og gå tilbake til samme side.
  3. Gå til «Tilbake», «Oversikt» eller «FåreQuiz» i toppfeltet og hør hva som leses opp.
- **Forventet:** Lenken leses opp med navnet sitt.
- **Faktisk:** VoiceOver leser også «brukte link», fordi nettleseren har besøkt lenken.
- **Forslag:** Ingen endring nødvendig, siden dette er nettleserens standard. Hvis gruppa vil endre det, kan det løses med en tydelig beskrivelse på lenkene.
- **Skjermbilde eller lenke:**
- **Status:** åpent punkt (nettleserens standard; gruppa velger om det skal endres)

### MAR-04: VoiceOver leser ikke spørsmålet på S9

- **Type:** feil
- **Skjermbilde:** S9 (ta quiz)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, Mac med VoiceOver
- **Steg for å gjenskape:**
  1. Slå på VoiceOver med Cmd+F5.
  2. Åpne en quiz og gå til et spørsmål (S9).
  3. Gå til svaralternativene med Tab, og hør hva som leses opp.
- **Forventet:** Spørsmålsteksten leses opp før svaralternativene (sjekklistens punkt 11).
- **Faktisk:** VoiceOver leser quizens navn, men ikke spørsmålet. Svaralternativene leses opp og fungerer.
- **Forslag:** Sjekk om spørsmålet leses når man går inn i gruppen av svaralternativer, og om `legend` må flyttes eller suppleres med `aria-labelledby` på gruppen. Dette er ikke testet i kode ennå.
- **Skjermbilde eller lenke:**
- **Status:** rettet i `a04bed1`: `<fieldset role="radiogroup" aria-labelledby="sporsmal">`, så spørsmålet er navnet på gruppen. Sjekk med VoiceOver

### MAR-05: S8 går for fort i testmodus til å høre stegene

- **Type:** observasjon
- **Skjermbilde:** S8 (generering)
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, Mac med VoiceOver, testmodus
- **Steg for å gjenskape:**
  1. Last opp `html-struktur-og-semantikk.pdf` under Webutvikling.
  2. Gå til S7 og trykk «Lag quiz».
  3. Prøv å høre statusmeldingene for «Leser filen», «Lager spørsmål» og «Sjekker quizen».
- **Forventet:** Hvert steg leses opp én gang, slik at man kan følge med.
- **Faktisk:** VoiceOver leste opp stegene, men det gikk så fort fra opplasting til ferdig quiz at det var vanskelig å følge med.
- **Forslag:** Test punkt 5 med ekte modell, der genereringen tar lenger tid, eller lag en kontrollert forsinkelse i testmodus for å kunne teste statusmeldingene.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`a9c27bd`): steget «Lager spørsmål» venter 10 sekunder i testmodus (`TESTMODUS_FORSINKELSE`). Sjekk punkt 5 i sluttkontrollen med VoiceOver

### MAR-06: poengsummen leses ikke opp når resultatet åpnes

- **Type:** feil
- **Skjermbilde:** S11 (resultat)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, Mac med VoiceOver
- **Steg for å gjenskape:**
  1. Slå på VoiceOver med Cmd+F5.
  2. Ta en quiz og lever den, slik at S11 vises.
  3. Lytt etter poengsummen, for eksempel «6 av 10 riktige», uten å markere den.
- **Forventet:** Poengsummen leses opp som statusmelding når siden åpnes (sjekklistens punkt 8).
- **Faktisk:** Poengsummen leses ikke opp. Den blir bare lest når man markerer den.
- **Forslag:** Sett poengsummen i en element med `role="status"`, slik at den leses opp når siden vises.
- **Skjermbilde eller lenke:**
- **Status:** rettet i `a04bed1`: poengsummen hadde alt `role="status"`, men en statusregion leses ikke ved sidelasting. Nå får den fokus (`tabindex="-1" autofocus` og `fokus.js`). Sjekk med VoiceOver

### MAR-07: feilmeldingen ved innlogging leses ikke opp

- **Type:** feil
- **Skjermbilde:** S1 (logg inn)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, Mac med VoiceOver
- **Steg for å gjenskape:**
  1. Slå på VoiceOver med Cmd+F5.
  2. Åpne `/logg-inn/`, skriv inn feil passord, og trykk Enter.
  3. Lytt etter om «Feil e-post eller passord.» blir lest opp.
- **Forventet:** Feilmeldingen leses opp, og fokus går til den (sjekklistens punkt 10).
- **Faktisk:** VoiceOver sier ikke feilmeldingen. Den vises på skjermen, men blir ikke lest opp.
- **Forslag:** Feilmeldingen har `autofocus` på en `div`, og det flytter ikke fokus. Sett `tabindex="-1"` og flytt fokus med JavaScript, eller bruk `role="alert"` slik at den leses opp uten å flytte fokus.
- **Skjermbilde eller lenke:**
- **Status:** rettet i `a04bed1`: meldingen hadde `role="alert"` og `autofocus`, men Safari flytter ikke fokus til en `div` med `autofocus`. `static/js/fokus.js` flytter nå fokus til `[autofocus]` på alle sider. Sjekk med VoiceOver

### MAR-08: KI-merket leses ikke før spørsmålet

- **Type:** feil
- **Skjermbilde:** S9 (ta quiz)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, Mac med VoiceOver
- **Steg for å gjenskape:**
  1. Slå på VoiceOver med Cmd+F5.
  2. Åpne et spørsmål på S9.
  3. Lytt etter om «Laget av KI» leses før spørsmålet.
- **Forventet:** KI-merket leses før spørsmålet (sjekklistens punkt 11, NFR-9).
- **Faktisk:** KI-merket leses ikke før spørsmålet. For å høre det må man trykke på teksten, eller vente til hele siden er lest opp.
- **Forslag:** Plasser KI-merket først i skjemaet, og gjør det tilgjengelig for skjermleser uten at brukeren må navigere dit.
- **Skjermbilde eller lenke:**
- **Status:** rettet i `a04bed1`: KI-merket får fokus når S9 åpnes, så det leses før spørsmålet. Sjekk med VoiceOver

### MAR-09: menyen er kuttet til venstre på smal skjerm

- **Type:** feil
- **Skjermbilde:** S16 (Nytt emne), med 320 px bredde
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC, Chrome med Device toolbar satt til 320 px
- **Steg for å gjenskape:**
  1. Sett Chrome til 320 px bredde.
  2. Gå til Nytt emne.
  3. Trykk på «Meny».
- **Forventet:** Menyen vises innenfor skjermen, med alle lenkene leselige.
- **Faktisk:** Menyen går ut til venstre, og teksten blir kuttet («versikt», «ytt emne», «ersonvernerklæring»). Det er ingen vannrett rulling, men lenkene er ikke leselige.
- **Forslag:** Plasser menyen slik at den ikke går utenfor skjermen, for eksempel full bredde under toppfeltet på smale skjermer.
- **Skjermbilde eller lenke:**
- **Status:** rettet i `a04bed1`: menyen åpnes i full bredde under toppfeltet på smal skjerm

### MAR-10: toppfeltet og menyen kuttes ved 200 % zoom

- **Type:** feil
- **Skjermbilde:** S12 (øv på feil), 200 % zoom i Chrome
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC, Chrome
- **Steg for å gjenskape:**
  1. Åpne en øvingsøkt på S12.
  2. Sett zoom til 200 % i Chrome.
  3. Se på toppfeltet, og trykk på «Meny».
- **Forventet:** Tilbake, Meny og lenkene i menyen er synlige og kan leses uten å skrolle sidelengs.
- **Faktisk:** «‹ Tilbake» går utenfor høyre kant. Meny-listen er kuttet, og teksten («Oversikt», «Nytt emne», «Personvernerklæring») forsvinner ut av skjermen.
- **Forslag:** La toppfeltet bryte linje ved stor zoom, og la menyen være full bredde under toppfeltet på smale skjermer.
- **Skjermbilde eller lenke:**
- **Status:** rettet i `a04bed1`: samme oppsett ved 200 % zoom, knappene bryter linje
