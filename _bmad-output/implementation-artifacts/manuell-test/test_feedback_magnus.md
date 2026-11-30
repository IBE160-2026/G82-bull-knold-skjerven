# Testtilbakemeldinger: Magnus Gjerstad

Slik fører du funn: se [README.md](README.md). ID-er: `MAG-01`, `MAG-02` …

## Testøkter

| Dato | Hva ble testet | Enhet, OS og nettleser | Modus (testmodus / ekte modell) |
|---|---|---|---|
| 29.11.2026 | Innlogging, emne, opplasting, quiz, Se over og lever, «Øv på feil». Testet uten å se på funnene til Christian og Martin | PC, Windows 11, nettleser ikke notert | testmodus |
| 29.11.2026 | Lage quiz (S8), ta quiz (S9) og dekningsgrad | PC, Windows 11, nettleser ikke notert | ekte modell (claude-sonnet-5-5) |

**Endret i gruppemøtet 29.11 (D1 i [test_feedback_samlet.md](test_feedback_samlet.md)):** alle funnene under rettes først, ett om gangen, også utseende og informasjonsvisning. Løkka kjøres etterpå for å forbedre ytterligere. Merknaden under gjelder bare løkka.

**Merknad om utseende og informasjonsvisning:** funnene under er bare noen få eksempler. Det finnes massevis flere slike feil, både i utseendet og i informasjonsvisningen. De skal ikke føres for hånd ett og ett. De skal rettes automatisk med en løkke i Claude Code:

- **Utseende:** kontrast, avstander, hierarki, lesbarhet og hva som ser ut som knapper og felt.
- **Informasjonsvisning:** hvilken informasjon som vises, hvor den vises, hvordan den er formulert, og når den skal forsvinne.

Claude går gjennom skjermbildene selv, finner feilene, retter dem og sjekker på nytt. Den itererer til den mener riktig informasjon vises på riktige sider, med riktig utseende. Funksjonalitet rettes på vanlig måte, ett funn om gangen.

## Oversikt

Funnene er delt i tre: utseende, informasjonsvisning og funksjonalitet. Utseende og informasjonsvisning rettes med den automatiske løkka, se merknaden over.

| ID | Type | Skjermbilde | Kort beskrivelse | Alvorlighet | Status |
|---|---|---|---|---|---|
| **Utseende** | | | | | |
| MAG-01 | feil | S1 | Det er ikke tydelig hva som er knapper og tekstfelt på innloggingssiden | alvorlig | åpen |
| MAG-02 | forbedring | alle | Tekst rett på den stripete bakgrunnen er vanskelig å lese; mangler en boks bak | mindre | avvist (Christian 30.11) |
| MAG-03 | forbedring | S4 | «Gi nytt navn» trekker blikket mest; bør være «Rediger» ved siden av «Slett emne», like tydelig | mindre | rettet (`36360cd`) |
| MAG-04 | forbedring | S5/S6 | Filfeltet viser «Choose File» og «No file chosen» på engelsk | mindre | rettet (`e5fc0b2`) |
| MAG-10 | forbedring | S8 | Ventesiden er stygg og gir ikke inntrykk av at noe laster | alvorlig | rettet (`617761e`) |
| MAG-11 | forbedring | S9 | Man må rulle for å trykke «Neste» på hvert spørsmål; siden må komprimeres | alvorlig | rettet (`89aeef7`) |
| **Informasjonsvisning** | | | | | |
| MAG-05 | informasjonsvisning | S5/S6 | «Velg en fil først» blir stående etter at en fil er valgt | mindre | rettet (`e5fc0b2`) |
| MAG-06 | informasjonsvisning | S4, S7 | Notatet får filendelsen i navnet («….pdf»), og navnet kan ikke endres | mindre | rettet (`a5d0d70`) |
| **Funksjonalitet** | | | | | |
| MAG-07 | forbedring | S10 | Meldingen om ubesvarte spørsmål lenker ikke til dem, så man går gjennom resten for å komme tilbake | alvorlig | rettet (`02d9129`) |
| MAG-08 | forbedring | S4, S12 | Man bør kunne øve på feilbanken for hele emnet, ikke bare per notat | mindre | rettet (`f028d1e`) |
| MAG-09 | feil | S12 | Etter 2 av 3 riktige står «Øv på feil (1)», men neste økt har alle tre spørsmålene | alvorlig | åpen (må gjenskapes) |
| MAG-12 | forbedring | S3, S4, S7 | Dekningsgraden må regnes ut på en annen måte | alvorlig | rettet (`d01d9c0`) |

## Del 1: Utseende

Rettes med den automatiske løkka. Funnene her er eksempler, og det finnes mange flere.

### MAG-01: Det er ikke tydelig hva som er knapper og tekstfelt på innloggingssiden

- **Type:** feil
- **Skjermbilde:** S1
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Logg ut og åpne `/logg-inn/`.
- **Forventet:** Tekstfeltene for e-post og passord og knappen «Logg inn» ser ut som felt og knapp.
- **Faktisk:** Det er ikke tydelig hva som er knapper og hva som er tekstfelt.
- **Forslag:** Synlig ramme og bakgrunn på feltene, og knappen i samme stil som resten av appen. Funnet ble gjort uavhengig av MAR-01 og MAR-02, men PR #18 kan rette det. Sjekk etter merge.
- **Skjermbilde eller lenke:**
- **Status:** åpen

### MAG-02: Tekst rett på den stripete bakgrunnen er vanskelig å lese

- **Type:** forbedring
- **Skjermbilde:** alle sider med kartbakgrunnen
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Åpne en side der tekst står rett på bakgrunnen, ikke i et kort.
- **Forventet:** Teksten er lett å lese.
- **Faktisk:** Mye tekst har ingen boks bak seg, og stripene i bakgrunnen gjør den vanskeligere å lese.
- **Forslag:** En halvgjennomsiktig boks bak teksten, for eksempel grå med 50 % gjennomsiktighet, eller kort som på resten av siden.
- **Skjermbilde eller lenke:**
- **Status:** avvist 30.11 (Christian): et halvgjennomsiktig felt bak innholdet ble prøvd i `89aeef7`, men gruppa vil beholde bakgrunnen slik den var, så det ble fjernet i `cdb9aea`. Kort og bokser rundt tekst brukes i stedet der det trengs (for eksempel SAM-10)

### MAG-03: «Gi nytt navn» trekker blikket på emnesiden

- **Type:** forbedring
- **Skjermbilde:** S4
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Åpne et emne.
- **Forventet:** Det viktigste på siden (notatene og «Last opp notat») trekker blikket først.
- **Faktisk:** Blikket trekkes mot «Gi nytt navn».
- **Forslag:** Bytt til en knapp «Rediger» ved siden av «Slett emne», med samme visuelle vekt. Ligner CHR-05.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`36360cd`). Ordet «Gi nytt navn» er beholdt, se samlet fil

### MAG-04: Filfeltet er på engelsk

- **Type:** forbedring
- **Skjermbilde:** S5/S6 (last opp notat)
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Åpne et emne og trykk «Last opp notat».
- **Forventet:** Norsk tekst, for eksempel «Velg fil» og «Ingen fil valgt».
- **Faktisk:** «Choose File» og «No file chosen». Det er nettleserens standardtekst for filfeltet, og den følger nettleserens språk, ikke `lang="nb"`.
- **Forslag:** Skjul det innebygde feltet visuelt og bruk en egen `<label>` som knapp med «Velg fil», og vis filnavnet eller «Ingen fil valgt» ved siden av. Feltet må fortsatt kunne nås med tastatur og skjermleser.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`e5fc0b2`): filfeltet er skjult visuelt, og «Velg fil» er en brun boks med filnavnet på norsk ved siden av. Uten JavaScript virker feltet, men filnavnet vises ikke

### MAG-10: Ventesiden ser ikke ut som om noe laster

- **Type:** forbedring
- **Skjermbilde:** S8 (lager quiz)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows 11, ekte modell
- **Steg for å gjenskape:**
  1. Lag en ny quiz med ekte modell, slik at genereringen tar tid.
- **Forventet:** Siden ser ordentlig ut og viser tydelig at noe skjer, for eksempel med en animasjon, en fremdriftsstolpe som beveger seg, eller tydelige steg som blir haket av.
- **Faktisk:** Siden er stygg, og man får ikke inntrykk av at noe laster.
- **Forslag:** Rettes i den automatiske løkka. Bruk reiseruten med fåret, som på S9, og la det aktive steget være tydelig markert. Respekter `prefers-reduced-motion`, og la statusmeldingene fortsatt leses opp (NFR-8).
- **Skjermbilde eller lenke:**
- **Status:** rettet (`617761e`): stegene står i et kort med reiseruten og fåret over. Fåret flytter seg per steg og svever mens quizen lages (av ved prefers-reduced-motion). Ferdige steg er grønne, og steget som pågår, er uthevet. Stegene leses fortsatt opp

### MAG-11: Man må rulle for å trykke «Neste» på hvert spørsmål

- **Type:** forbedring
- **Skjermbilde:** S9 (ta quiz)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows 11, ekte modell
- **Steg for å gjenskape:**
  1. Start en quiz og svar på et spørsmål.
- **Forventet:** Spørsmålet, de tre alternativene og «Neste» får plass på skjermen uten rulling.
- **Faktisk:** Man må rulle ned for å trykke «Neste» på hvert spørsmål.
- **Forslag:** Rettes i den automatiske løkka. Komprimer siden: mindre luft rundt reiseruten og flashcardet, mindre polstring på alternativene, og «Forrige» og «Neste» rett under alternativene. Sjekk på en vanlig PC-skjerm og på mobil, og ved 200 % tekst.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`89aeef7`): mindre luft rundt KI-merket, reiseruten og flashcardet. Neste har 75 px klaring på en 1366×657-skjerm og 150 px på mobil (390×844), målt med Playwright. «Se over og lever» står bare på siste spørsmål (SAM-02)

## Del 2: Informasjonsvisning

Rettes med den automatiske løkka. Funnene her er eksempler, og det finnes mange flere.

### MAG-05: «Velg en fil først» blir stående etter at en fil er valgt

- **Type:** informasjonsvisning
- **Skjermbilde:** S5/S6 (last opp notat)
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Trykk «Last opp» uten å velge fil. Feilmeldingen «Velg en fil først.» vises.
  2. Velg en fil.
- **Forventet:** Feilmeldingen forsvinner når en fil er valgt.
- **Faktisk:** Feilmeldingen blir stående.
- **Forslag:** Fjern meldingen (og `aria-invalid`) i `opplasting.js` når filfeltet endres. Uten JavaScript forsvinner den ved neste innsending.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`e5fc0b2`): feilen og `aria-invalid` fjernes når en fil velges

### MAG-06: Notatet får filendelsen i navnet, og navnet kan ikke endres

- **Type:** informasjonsvisning
- **Skjermbilde:** S4, S7
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Last opp en PDF.
- **Forventet:** Notatet heter det samme som filen, uten endelsen, og navnet kan endres.
- **Faktisk:** Notatet heter for eksempel «html-struktur-og-semantikk.pdf» (originalnavnet), og det finnes ingen måte å endre navnet på.
- **Forslag:** Vis navnet uten endelse som standard, og legg til «Gi nytt navn» eller «Rediger» for notatet, som for emnet. Originalnavnet kan lagres som før.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`a5d0d70`, story 7.3): notatet heter filnavnet uten endelse, og «Gi nytt navn» står nederst på notatsiden. Originalnavnet beholdes i databasen

## Del 3: Funksjonalitet

Rettes ett funn om gangen.

### MAG-07: Ubesvarte spørsmål kan ikke nås direkte fra meldingen

- **Type:** forbedring
- **Skjermbilde:** S10 (Se over og lever)
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Svar på alle spørsmålene i en quiz unntatt for eksempel spørsmål 3.
  2. Gå til «Se over og lever».
- **Forventet:** Man kan gå rett til spørsmål 3, svare og levere, uten å gå gjennom 4–10 på nytt.
- **Faktisk:** Meldingen sier for eksempel «Du har ikke svart på spørsmål 6, 7, 8, 9 og 10. Du kan levere når alle spørsmålene er besvart.», og numrene er ikke lenker. Lista over på siden («Spørsmål 3 – ikke besvart») har lenker, men den oppfattes ikke som en vei tilbake. Etter svaret på spørsmål 3 går «Neste» til spørsmål 4, ikke tilbake til S10.
- **Forslag:** Gjør numrene i meldingen til lenker. Når man kommer fra S10, bør «Neste» eller en egen knapp gå tilbake til S10, eller til neste ubesvarte spørsmål. Skill de ubesvarte tydeligere ut i lista.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`02d9129`): numrene er lenker, ubesvarte står i egen ramme, og «Se over og lever» er en synlig knapp på S9

### MAG-08: Øve på feilbanken for hele emnet

- **Type:** forbedring
- **Skjermbilde:** S4, S12
- **Alvorlighet:** mindre
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Ha feil i flere notater i samme emne.
- **Forventet:** Man kan øve på alle feilene i emnet i én økt.
- **Faktisk:** «Øv på feil» finnes bare per notat (S7 og S11).
- **Forslag:** En knapp «Øv på feil (N)» på emnesiden. Dette endrer AD-6 (`Okt.notat` er alltid satt) og AD-16, så det må avgjøres i gruppa. Henger sammen med CHR-06, som spør om det motsatte (per quiz).
- **Skjermbilde eller lenke:**
- **Status:** rettet (`f028d1e`, story 7.2): «Øv på feil (N)» på emnesiden øver på feilene fra alle notatene i emnet

### MAG-09: «Øv på feil (1)», men neste økt har alle tre spørsmålene

- **Type:** feil
- **Skjermbilde:** S12
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows 11
- **Steg for å gjenskape:**
  1. Ha 3 spørsmål i feilbanken for et notat, og start «Øv på feil».
  2. Svar riktig på 2 av 3 og lever.
  3. Resultatet viser «Øv på feil (1)». Trykk på den.
- **Forventet:** Den nye økten har bare det ene spørsmålet som er igjen i feilbanken.
- **Faktisk:** Den nye økten har alle tre spørsmålene.
- **Forslag:** Gjenskap med testbrukeren. Telleren og innholdet i økten skal komme fra de samme åpne radene (`apne_rader`), så sjekk om en påbegynt øvingsøkt ble fortsatt i stedet for at en ny ble laget, eller om knappen viser feil tall.
- **Skjermbilde eller lenke:**
- **Status:** åpent punkt (kunne ikke gjenskapes 30.11). I testene gir telleren og den neste økten samme tall både når ingen og når to spørsmål blir lært (`TellerMotNyOktTest`). Merk at ett riktig svar ikke er nok: to riktige på rad trengs, så med ferske rader blir alle tre igjen. Prøv igjen og noter tallet på knappen og i økten hvis det skjer.

### MAG-12: Dekningsgraden må regnes ut på en annen måte

- **Type:** forbedring
- **Skjermbilde:** S3, S4, S7
- **Alvorlighet:** alvorlig
- **Dato og enhet:** 29.11.2026, PC med Windows 11, ekte modell
- **Steg for å gjenskape:**
  1. Ta quizer på et notat og se dekningsgraden på S7, S4 og S3.
- **Forventet:** Dekningsgraden gir et riktig bilde av hvor godt man kan stoffet.
- **Faktisk:** Måten den regnes ut på i dag, gir ikke det bildet. I dag er den 0,2 × lett + 0,3 × middels + 0,5 × vanskelig, der hvert nivå er andelen spørsmål med minst ett riktig svar og ingen åpen rad i feilbanken (FR-24, FR-25, AD-4).
- **Forslag:** Diskuteres i gruppemøtet 29.11 om kvelden. En ny regel endrer FR-24, FR-25 og AD-4 og må inn i PRD-en og arkitekturen før koden endres. Regelen finnes bare i `studier/services/dekningsgrad.py`, så selve kodeendringen blir liten.
- **Skjermbilde eller lenke:**
- **Status:** rettet (`d01d9c0`, story 7.1): bare nivåer med et levert svar teller, og eksemplet gir nå 12 %
