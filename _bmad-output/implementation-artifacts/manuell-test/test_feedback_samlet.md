# Testtilbakemeldinger: samlet

Samlet fra [Magnus](test_feedback_magnus.md), [Christian](test_feedback_christian.md) og [Martin](test_feedback_martin.md) til gruppemøtet 29.11.2026. Personfilene står som før og har de fulle beskrivelsene. Her står hvert funn én gang, og funn om samme problem er slått sammen. De opprinnelige ID-ene er beholdt, så man kan slå opp i personfilene.

Nye funn føres her med ID `SAM-01`, `SAM-02` …, etter malen i [README.md](README.md).

## Beslutninger og diskusjon i møtet

Alle punktene ble avgjort i møtet 29.11. D4 er Claudes beste valg og kan justeres etter senere testing.

### D1: Arbeidsmåte (avgjort)

1. **Først** rettes alt som står i denne fila, ett funn om gangen. Det gjelder også utseende og informasjonsvisning. Forslagene i funnene følges.
2. **Deretter** kjører Claude en løkke som kan forbedre design og informasjonsvisning ytterligere, innenfor faste rammer for UU og kontrast. Til slutt oppdateres DESIGN.md og EXPERIENCE.md, så de stemmer med appen.

Funksjonsfeil rettes med `bmad-build`. Merknaden i Magnus' fil om at utseende og informasjonsvisning bare rettes i løkka, gjelder ikke lenger.

### D2: «Øv på feil» og oversikten (avgjort)

- **«Øv på feil»** kan startes for **ett notat**, som i dag, eller for **et emne**, med feilene fra alle notatene i emnet. MAG-08 tas med. «Per quiz» (CHR-06) blir ikke laget.
- Øving for et emne endrer PRD-en (FR-21–FR-23) og arkitekturen (AD-6, der `Okt.notat` alltid er satt, og AD-16). Den må derfor inn med `bmad-correct-course` før koden endres.
- **Oversikten (S3):** emnene kommer først, og «Fortsett der du slapp» flyttes under dem. Det henger sammen med CHR-01.

### D3: Dekningsgraden (avgjort)

**Beslutning:**
- Et nivå teller med når man har levert minst én quiz eller øving på nivået. Nivåer man ikke har gjort, trekker ikke ned.
- Vektene regnes bare over nivåene som teller.
- Gruppa godtar at den som bare har tatt lett og har alt riktig, får 100 %.

Valget mellom (a) og (b) under er avgjort: (a).

**Regel:** Dekningsgraden bestemmes bare av det man har gjort. Det man ikke har begynt på ennå, trekker den ikke ned.

Eksempel: lett 0 %, middels 20 %, ingen quiz på vanskelig.

- **I dag:** 0,2 × 0 + 0,3 × 20 + 0,5 × 0 = **6 %**. Vanskelig teller som 0.
- **Ny regel:** vektene regnes bare over nivåene man har gjort. Det gir (0,2 × 0 + 0,3 × 20) / (0,2 + 0,3) = **12 %**.

Vektene beholder forholdet mellom seg (2 : 3 : 5), så vanskelige spørsmål teller fortsatt mest når man har tatt dem.

**Spørsmål igjen:** Når er et nivå «gjort»?
- **(a) Forslag:** når man har levert minst én quiz eller øving på nivået. Da gir en laget, men ikke tatt quiz ikke trekk. En ny quiz på et nivå man allerede har tatt, kan fortsatt trekke ned til spørsmålene er besvart.
- **(b)** Bare besvarte spørsmål teller. Da trekker ingenting ned, men tallet blir mer «andel riktige» enn «hvor mye av stoffet man dekker».

**Følge av regelen:** Den som bare har tatt lett og har alt riktig, får 100 %. Det må vi være enige om.

**Endres:**
- FR-24, FR-25 og AD-4, via `bmad-correct-course`.
- `studier/services/dekningsgrad.py`. I dag teller et nivå uten quiz som 0 der.
- Forklaringen på S7. «Uten quiz på vanskelig kommer du ikke over 50 %» skal bort.
- Testene for dekningsgraden.

### D4: Flyten fra «Se over og lever» til resultat og øving (avgjort)

**Beslutning:** Gruppa ba Claude velge det som trolig fungerer best. Valgene kan endres etter senere testing.

- **A. Tilbake til S10 (A1):**
  - Numrene i meldingen om ubesvarte spørsmål blir lenker til spørsmålene.
  - De ubesvarte skilles tydeligere ut i lista på S10.
  - «Se over og lever» på S9 blir en synlig knapp ved siden av «Forrige» og «Neste», ikke en liten tekstlenke. **Endret 30.11 (SAM-02):** knappen står bare på siste spørsmål, der den erstatter «Neste».
  - «Neste» virker som før.
  - Er alle spørsmålene besvart, men økten ikke levert, går «Fortsett» til S10. I dag går den til spørsmål 1.
- **B. Knappene etter resultatet:** S11 og S12 får de samme valgene, i denne rekkefølgen:
  1. «Øv på feil (N)», som hovedknapp når feilbanken ikke er tom.
  2. «Ta på nytt» eller «Fortsett», bare etter en vanlig quiz.
  3. «Tilbake til notatet», eller «Tilbake til emnet» etter øving for et emne.
  4. «Avslutt», som går til Oversikt (S3).

  Brødsmulene dekker veien til emnet etter øving for et notat, så det blir ikke en egen knapp for det.
- **C.** «Øv på feil (N)» på resultatsiden gjelder det samme som økten man nettopp leverte: emnet etter øving for et emne, ellers notatet.
- **MAG-09** rettes først, fordi telleren på den samme knappen er feil.

Bakgrunnen for valgene står under.

**Slik er det i dag:**

1. **S9:** Under hvert spørsmål står «Forrige», «Neste» og en lenkeknapp «Se over og lever».
2. **S10:** Her står en liste «Spørsmål N – besvart / ikke besvart» med lenker. Har man ubesvarte spørsmål, står det også en melding som «Du har ikke svart på spørsmål 6, 7 …». Numrene i meldingen er ikke lenker, og «Lever» er sperret.
3. Trykker man på et ubesvart spørsmål i lista, kommer man til S9. Etter svaret går «Neste» til spørsmålet etter, ikke tilbake til S10. Veien tilbake er «Se over og lever» under spørsmålet, men den ble ikke lagt merke til (MAG-07).
4. **S11 og S12** er den samme siden. Under resultatet står knappene:
   - «Ta på nytt» eller «Fortsett», bare etter en vanlig quiz
   - «Øv på feil (N)» når feilbanken ikke er tom
   - lenken «Tilbake til notatet»

   Etter øving er det altså bare «Øv på feil (N)» og «Tilbake til notatet» (CHR-03).
5. Telleren på «Øv på feil (N)» på S12 viste 1, men økten fikk 3 spørsmål (MAG-09). Det er en feil, og den rettes uansett.

**Dette må vi avgjøre:**

- **A. Tilbake til S10:**
  - **A1:** Gjør numrene i meldingen til lenker, og gjør «Se over og lever» til en synlig knapp. Det er lite arbeid, og «Neste» oppfører seg som før.
  - **A2:** I tillegg går «Neste» til neste ubesvarte spørsmål, og tilbake til S10 når alle er besvart. Det er mer logikk på S9.
  - **Forslag:** A1.
- **B. Knappene etter resultatet:** CHR-03 vil ha «Tilbake til emnet», «Øv på feil (N)» og «Avslutt» (til Oversikt). Spørsmålene er:
  - Skal «Tilbake til notatet» erstattes eller stå i tillegg?
  - Skal S11 og S12 ha de samme valgene? De er samme mal, så det er enklest.
  - **Forslag:** samme sett på begge. Det består av «Øv på feil (N)», «Ta på nytt» (bare S11), «Tilbake til notatet» eller «Tilbake til emnet» (det man kom fra) og «Avslutt».
- **C. Hva gjelder «Øv på feil (N)» på resultatsiden?** Etter D2 kan øving gjelde ett notat eller et helt emne.
  - **Forslag:** knappen gjelder det samme som økten man nettopp leverte. Etter emneøving gjelder den emnet, ellers notatet.

### D5: Nytt navn på notater (avgjort)

MAG-06 implementeres før levering. Det er den samme funksjonen som «Gi nytt navn» for emner (`endre_navn` og `gi_nytt_navn`), tatt i bruk for notater også. Emne og notat får samme mønster og samme ord, og plasseringen følger MAG-03 og CHR-05: liten, sammen med «Slett».

- **Navnet:** Notatet vises uten filendelse som standard.
- **Datamodellen:** `Notat` har i dag bare `originalnavn`. Skal originalnavnet beholdes, slik MAG-06 foreslår, trenger `Notat` et nytt felt, for eksempel `navn`, og en migrering. Datamodellen i arkitekturen oppdateres med det samme.
- **Ordet:** MAG-03 foreslår «Rediger» i stedet for «Gi nytt navn». Velges når funnet rettes, og gjelder både emne og notat.

### D6: Små avklaringer (avgjort)

**Beslutninger:**
1. **MAR-03** avvises med begrunnelsen «nettleserens standard».
2. **MAR-05:** I testmodus tar det 10 sekunder å hente spørsmålene, så testmodus føles «ekte». Pausen ligger i steget «Lager spørsmål», som med ekte modell, og styres av `TESTMODUS_FORSINKELSE` (standard 10). `ki.tving_testmodus()` setter den til 0, så testene, CI og `seed_testdata` ikke venter (AD-12). **Rettet i `a9c27bd`.**
3. **Kontrast:** Feilfargen endres til `#963D1C` (4,73:1 over kartlinjene). Endringen gjøres i DESIGN.md og `static/css/input.css`, og så bygges CSS-en på nytt med `sh scripts/bygg-css.sh`. **Rettet i `44c560e`.** Terrakotta-aksenten i «Øv på feil» bruker samme farge.
4. **«Påbegynt»:** Teksten viser spørsmålet man fortsetter på. Med 4 svar står det «spørsmål 5 av 10». Tallet hentes fra `forste_ubesvarte`, den samme funksjonen som «Fortsett» bruker, så det stemmer også når man har hoppet over et spørsmål. Er alle besvart, går «Fortsett» til S10 (D4), og teksten sier for eksempel «alle 10 besvart». Teksten endres alle stedene den står: S3, S7 og øving (`_ov_knapp`). **Rettet i `02d9129`.**

Bakgrunnen for hvert punkt:

**1. MAR-03: VoiceOver sier «brukte link»**
- **Hva skjer:** Nettleseren husker hvilke lenker man har besøkt. VoiceOver leser det opp som «brukte link» på lenker som «Tilbake», «Oversikt» og «FåreQuiz». Det skjer på alle nettsider og er ikke en feil i appen.
- **Kan det endres?** Bare med triks som gjør lenkene dårligere, for eksempel ved å gjøre dem til knapper eller gi dem unike URL-er. Informasjonen er også nyttig for noen skjermleserbrukere.
- **Forslag:** Avvis, med begrunnelsen «nettleserens standard».

**2. MAR-05: S8 går for fort i testmodus**
- **Hva skjer:** I testmodus hentes quizen fra ferdige mock-svar i `ki/mock/`, så de tre stegene på S8 er ferdige på under ett sekund:
  1. «Leser filen»
  2. «Lager spørsmål»
  3. «Sjekker quizen»

  Statusmeldingene blir sendt, men VoiceOver rekker ikke å lese dem før siden går videre. Med ekte modell tar genereringen lenger tid, så vanlige brukere merker ikke dette.
- **Hvorfor det betyr noe:** Punkt 5 i sluttkontrollen (6.3) skal sjekke at stegene leses opp. Sensor kjører i testmodus og ser heller aldri ventesiden ordentlig, noe som også angår MAG-10.
- **Valg:**
  - **(a)** Test punkt 5 bare med ekte modell. Det koster API-kall, og bare den som har nøkkelen kan gjøre det.
  - **(b)** Legg inn en kort, fast pause per steg i testmodus, for eksempel 1–2 sekunder. Da kan alle teste, og sensor ser ventesiden.
- **Forslag:** (b).

**3. Kontrast på feiltekst over kartlinjene (åpent punkt fra 6.3)**
- **Hva skjer:** Feilfargen `#A34420` er god nok på kort (6,59:1 mot `surface`). Der feilteksten står rett på sidebakgrunnen og en kartlinje går bak bokstavene, faller kontrasten til 4,14:1. Kravet i WCAG 1.4.3 er 4,5:1.
- **Hvor:** Feilmeldinger utenfor kort på S6, S9, S10 og S16, og lenken «Slett emne» på S4.
- **Uenighet i 6.3:** Sluttkontrollen vurderte teksten som lesbar for øyet, men målingen er under kravet.
- **Valg:**
  - **(a)** Endre fargen til `#963D1C`. Det gir 4,73:1 over linjene og virker overalt. Endringen er én verdi i DESIGN.md og `static/css/input.css`, og så bygges CSS-en på nytt.
  - **(b)** Legg en bakgrunn (`bg-surface`) bak feilmeldingene. Det henger sammen med MAG-02, som vil ha bokser bak tekst på bakgrunnen.
- **Forslag:** (a), fordi det er minst arbeid og dekker alle tilfellene. MAG-02 rettes i tillegg.

**4. «Påbegynt – spørsmål N av M» (åpent punkt fra 6.1)**
- **Hva skjer:** Teksten står på kortene under «Fortsett der du slapp» (S3) og på quizkortene (S7). Tallet regnes ut som antall svar, men minst 1:

  | Antall svar | Teksten sier | Man fortsetter på |
  |---|---|---|
  | 0 | «spørsmål 1 av 10» | spørsmål 1 |
  | 4 | «spørsmål 4 av 10» | spørsmål 5 |

  Samme tekst betyr altså to forskjellige ting.
- **Valg:**
  - **(a)** «4 av 10 besvart». Teksten sier hva tallet er.
  - **(b)** «Fortsett på spørsmål 5 av 10». Teksten sier hvor man havner.
- **Forslaget var (a), men gruppa valgte (b).** Se beslutningen over. Teksten lages i `studier/views.py`, linje 236 og 310, og for S3 i visningen for oversikten. Testene som sjekker teksten, må også endres.

## Oversikt

Funnene er sortert etter skjermgruppe. Alvorlighet for sammenslåtte funn er den høyeste av de opprinnelige. «D1»–«D6» i statusfeltet viser til punktene over.

| ID | Skjermbilde | Kort beskrivelse | Type | Alvorlighet | Status |
|---|---|---|---|---|---|
| **S1: Innlogging** | | | | | |
| [MAG-01](test_feedback_magnus.md), [MAR-01](test_feedback_martin.md), [MAR-02](test_feedback_martin.md) | S1 | Skjemaet lå nederst, og felt og knapp var vanskelige å se. Se sammenslåtte funn | feil | alvorlig | rettet i `744667a` (PR #18), bekreftet i nettleser av Martin 11.12 (`d87bc9e`) |
| [MAR-07](test_feedback_martin.md) | S1 | Feilmeldingen ved feil innlogging leses ikke opp | UU | alvorlig | rettet i `a04bed1`: fokus flyttes til meldingen med fokus.js. OK med NVDA 7.12 (sluttkontroll-6-3.md, avsnitt 6) |
| **S3 og S4: Oversikt og emne** | | | | | |
| [CHR-01](test_feedback_christian.md) | S3 | «Fortsett der du slapp» blir rotete og skyver emnene ned. Avgjort: emnene først, «Fortsett der du slapp» under. Sammenslåing med `<details>` står fortsatt som forslag | forbedring | mindre | rettet i `36360cd`: emnene først, siste forsøk vises, resten i `<details>` |
| [CHR-02](test_feedback_christian.md) | S4 | «I feilbanken» → «Spørsmål i feilbanken» i flisen og på notatkortene | forbedring | kosmetisk | rettet i `36360cd` |
| [CHR-04](test_feedback_christian.md) | S4 | Mangler h2 over notatene, for eksempel «Notater og quizer» | forbedring | mindre | rettet i `36360cd`. Endret 3.12: h2-en er bare for skjermleser, se SAM-08 |
| [MAG-03](test_feedback_magnus.md), [CHR-05](test_feedback_christian.md) | S4 | «Gi nytt navn» er for synlig og tar for mye plass. Se sammenslåtte funn | forbedring | mindre | rettet for emner i `36360cd`. Notater fikk samme mønster i `a5d0d70` (story 7.3) |
| [MAG-08](test_feedback_magnus.md) | S4, S12 | «Øv på feil» for hele emnet, i tillegg til per notat | forbedring | mindre | rettet i `f028d1e` (story 7.2), må sjekkes i nettleser |
| [MAG-12](test_feedback_magnus.md) | S3, S4, S7 | Dekningsgraden trekkes ned av nivåer man ikke har gjort | forbedring | alvorlig | rettet i `d01d9c0` (story 7.1), må sjekkes i nettleser |
| **S5–S8: Opplasting og generering** | | | | | |
| [MAG-04](test_feedback_magnus.md) | S5/S6 | Filfeltet viser «Choose File» og «No file chosen» på engelsk | forbedring | mindre | rettet i `e5fc0b2`: brun «Velg fil»-boks og filnavn på norsk |
| [MAG-05](test_feedback_magnus.md) | S5/S6 | «Velg en fil først» blir stående etter at en fil er valgt | informasjonsvisning | mindre | rettet i `e5fc0b2` |
| [MAG-06](test_feedback_magnus.md) | S4, S7 | Notatet får filendelsen i navnet («….pdf»), og navnet kan ikke endres. Vis navnet uten endelse, og gi notater «Gi nytt navn» som emner | informasjonsvisning | mindre | rettet i `a5d0d70` (story 7.3), må sjekkes i nettleser |
| [MAG-10](test_feedback_magnus.md) | S8 | Ventesiden er stygg og ser ikke ut som om noe laster | forbedring | alvorlig | rettet i `617761e`: reiseruten med fåret som svever, og tydelige steg. Kan nå sjekkes i testmodus (MAR-05, `a9c27bd`) |
| [MAR-05](test_feedback_martin.md) | S8 | I testmodus går S8 for fort til å følge stegene med VoiceOver | observasjon | mindre | rettet i `a9c27bd`: 10 s i «Lager spørsmål» (`TESTMODUS_FORSINKELSE`), må sjekkes med VoiceOver |
| **S9–S12: Quiz, levering, resultat og øving** | | | | | |
| [MAG-11](test_feedback_magnus.md) | S9 | Man må rulle for å trykke «Neste» på hvert spørsmål | forbedring | alvorlig | rettet i `89aeef7`: Neste har 75 px klaring på 1366×657 og 150 px på mobil (målt med Playwright) |
| [MAR-04](test_feedback_martin.md) | S9 | VoiceOver leser quizens navn, men ikke spørsmålsteksten | UU | alvorlig | rettet i `a04bed1`: radiogroup med spørsmålet som navn. OK med NVDA 7.12 (sluttkontroll-6-3.md, avsnitt 6) |
| [MAR-08](test_feedback_martin.md) | S9 | KI-merket «Laget av KI» leses ikke før spørsmålet | UU | alvorlig | rettet i `a04bed1`: KI-merket får fokus først. OK med NVDA 7.12 (sluttkontroll-6-3.md, avsnitt 6) |
| [MAG-07](test_feedback_magnus.md) | S10 | Meldingen om ubesvarte spørsmål lenker ikke til dem | forbedring | alvorlig | rettet i `02d9129` (D4 A), må sjekkes i nettleser |
| [MAR-06](test_feedback_martin.md) | S11 | Poengsummen leses ikke opp når resultatet åpnes | UU | alvorlig | rettet i `a04bed1`: poengsummen får fokus. OK med NVDA 7.12 (sluttkontroll-6-3.md, avsnitt 6) |
| [MAG-09](test_feedback_magnus.md) | S12 | «Øv på feil (1)», men neste økt har alle tre spørsmålene | feil | alvorlig | kunne ikke gjenskapes 30.11. Telleren og den nye økten gir samme tall i testene (regresjonstest lagt til). Magnus prøver igjen og noterer stegene hvis det skjer |
| [CHR-03](test_feedback_christian.md) | S12 | Tre tydelige valg når «Øv på feil» er ferdig | forbedring | mindre | rettet: B i `02d9129`, C i `f028d1e` (story 7.2) |
| [CHR-06](test_feedback_christian.md) | S7, S12 | Skal «Øv på feil» samle alle feilene i notatet, eller være per quiz? | observasjon | mindre | avvist i D2: øving per notat og per emne, ikke per quiz |
| **Globalt: Toppfelt, meny, bakgrunn og fremdrift** | | | | | |
| [MAG-02](test_feedback_magnus.md) | alle | Tekst rett på den stripete bakgrunnen er vanskelig å lese | forbedring | mindre | avvist 30.11 (Christian): feltet bak innholdet ble fjernet igjen i `cdb9aea`, fordi gruppa vil beholde bakgrunnen slik den var. Feilfargen er endret i `44c560e` (D6.3) |
| [MAR-09](test_feedback_martin.md), [MAR-10](test_feedback_martin.md) | S16, S12, toppfeltet | Menyen og «Tilbake» kuttes ved 320 px og ved 200 % zoom. Se sammenslåtte funn | UU | alvorlig | rettet i `a04bed1`: sjekket med skjermbilder og nettlesertest ved 320 px og 640 px (200 %) |
| [MAR-03](test_feedback_martin.md) | S3, toppfeltet | VoiceOver leser «brukte link» på besøkte lenker | observasjon | kosmetisk | avvist (nettleserens standard, D6) |
| SAM-01 | S3, S4, S6b, S7, S8, S9 | Det er ikke konsistent når sauen vises i fremdriftsstolpene | forbedring | mindre | rettet i `0f59a92`: sauen er med på alle stolper, også på S8 (`617761e`) |
| SAM-02 | S9 | «Se over og lever» trengs ikke på hvert spørsmål. Den bør erstatte «Neste» på siste spørsmål | forbedring | mindre | rettet i `4a9e136`, må sjekkes i nettleser |
| SAM-03 | S11, S12 | Valgene etter resultatet bør være brune bokser ved siden av hverandre | forbedring | kosmetisk | rettet i `80c60c2`, må sjekkes i nettleser |
| SAM-04 | S4, S7 | «Slett emne» som rød boks over «Gi nytt navn», og «Gi nytt navn» omdøpt til «Endre emnenavn» som boks | forbedring | kosmetisk | rettet i `0e029e1`, må sjekkes i nettleser |
| SAM-05 | S5/S6 | «Last opp» hvit og over meldingen om KI-tjenesten | forbedring | kosmetisk | rettet i `84ab622`, må sjekkes i nettleser |
| SAM-06 | S4 | Sauen mangler i flisen for emnets dekningsgrad | forbedring | kosmetisk | rettet i `67dceee`, må sjekkes i nettleser |
| SAM-07 | toppfeltet | «Logg ut» skal se ut som «Tilbake» og «Meny» | forbedring | kosmetisk | rettet i `115bc7f`, må sjekkes i nettleser |
| SAM-08 | S4 | «Notater og quizer» skal stå over «Øv på feil» | forbedring | kosmetisk | rettet i `890c74a`. Endret 3.12: overskriften er skjult visuelt |
| SAM-09 | S3 | «Vis N påbegynte til» bør være en hvit boks | forbedring | kosmetisk | rettet i `a089578`, må sjekkes i nettleser |
| SAM-10 | S3 | «Fortsett der du slapp» som én boks, med «Vis N påbegynte til» i samme boks og like stor som «Fortsett quizen» | forbedring | kosmetisk | rettet i `cdb9aea`, må sjekkes i nettleser |
| SAM-11 | alle | En strek under overskriftene og under emnenavnene på S3 | forbedring | kosmetisk | rettet i `cdb9aea`, må sjekkes i nettleser |

## Sammenslåtte og nye funn

### MAG-01, MAR-01 og MAR-02: Innloggingsskjemaet var vanskelig å finne og bruke

- **Skjermbilde:** S1
- **Alvorlighet:** alvorlig
- **Faktisk (før PR #18):** Skjemaet lå nederst, under hero-teksten, flashcardene og informasjonskortene. Feltene for e-post og passord hadde ingen ramme eller bakgrunn, så det var vanskelig å se hva som var felt og hva som var knapp.
- **Retting:** PR #18 er merget i `744667a`. Skjemaet står nå først. Feltene har `border-border-control` og `bg-surface`, og knappen har samme stil som resten av appen. Sjekket i HTML-en 29.11, men ikke visuelt.
- **Status:** rettet i `744667a`, må sjekkes i nettleser

### MAG-03 og CHR-05: «Gi nytt navn» er for synlig på emnesiden

- **Skjermbilde:** S4
- **Alvorlighet:** mindre
- **Faktisk:** «Gi nytt navn» står som en egen boks i full bredde med kant og fet skrift, mellom «Last opp notat» og notatkortene. Den trekker blikket mer enn notatene.
- **Forslag:** Gjør den liten og plasser den sammen med «Slett emne», med samme visuelle vekt. Behold `<details>`, så den virker uten JavaScript, og minst 44 px trykkflate. MAG-03 foreslår ordet «Rediger». Notater får samme knapp (D5), så ordet må passe for begge.
- **Retting:** «Gi nytt navn» er nå en liten lenke (`<details>`, minst 44 px) nederst på S4, rett over «Slett emne» og med samme vekt. Ordet «Gi nytt navn» er beholdt, fordi det sier nøyaktig hva knappen gjør, og «Rediger» kan tolkes som å endre innholdet i notatet. Det samme ordet brukes for notater (MAG-06).
- **Status:** rettet i `36360cd`, må sjekkes i nettleser

### MAR-09 og MAR-10: Menyen og toppfeltet kuttes på smal skjerm og ved stor zoom

- **Skjermbilde:** toppfeltet, sett på S16 ved 320 px og på S12 ved 200 % zoom
- **Alvorlighet:** alvorlig
- **Faktisk:** Ved 320 px går menyen ut til venstre, og lenkene blir kuttet («versikt», «ytt emne»). Ved 200 % zoom går «‹ Tilbake» utenfor høyre kant, og menylisten kuttes.
- **Forslag:** La toppfeltet bryte linje ved stor zoom, og vis menyen i full bredde under toppfeltet på smale skjermer. Det retter begge funnene.
- **Retting:** Under `sm` står knappene på egen linje under logoen, og under `md` åpnes menyen i full bredde rett under toppfeltet (`details` er ikke `relative` der, så menyen plasseres mot toppfeltet). 200 % zoom på en vanlig skjerm gir samme oppsett. Sjekket med skjermbilder ved 320 px og 640 px uten kutt eller vannrett rulling, og i `test_mobil_s3_testbrukeren_meny_apen`.
- **Status:** rettet i `a04bed1`

### SAM-01: Det er ikke konsistent når sauen vises i fremdriftsstolpene

- **Type:** forbedring (utseende)
- **Skjermbilde:** S3, S4, S6b, S7, S8, S9
- **Alvorlighet:** mindre
- **Dato:** 29.11.2026, funnet i gruppemøtet
- **Faktisk:** Fremdriftsstolpen (`reiserute`) finnes i to varianter:

  | Variant | Hvor | Mal |
  |---|---|---|
  | Med sauen og flagget | S7 (dekningsgraden for notatet) og S9 (fremdriften i quizen) | `partials/reiserute.html` |
  | Uten sauen | S3 (dekningsgraden på emnekortene) | `oversikt.html`, linje 55 |
  | Uten sauen | S4 (dekningsgraden på notatkortene) | `emne.html`, linje 61 |
  | Uten sauen | S6b (opplasting) | `last_opp.html`, linje 42 |
  | Ingen stolpe | S8 (generering), bare en liste med steg | |

  Det finnes ingen regel for når sauen er med.
- **Forslag:** Bestem én regel og skriv den inn i DESIGN.md (Komponenter). Den enkleste regelen er at sauen er med når stolpen er hovedsaken på siden: S6b, S7, S8 og S9. Da bruker alle disse `partials/reiserute.html`. Kortlister med mange stolper (S3 og S4) får en enkel stolpe uten sau, så de ikke blir rotete. Vil gruppa ha sauen overalt, bytter S3 og S4 også til partialen. S8 henger sammen med MAG-10.
- **Avgjort 30.11 (Christian):** sauen i luftballongen skal være med hver gang en fremdriftsstolpe vises.
- **Retting:** S3, S4 og S6b bruker nå `partials/reiserute.html`, som S7 og S9. `opplasting.js` flytter sauen sammen med streken på S6b. S8 fikk stolpen med sauen i `617761e` (MAG-10). DESIGN.md (Komponenter) oppdateres i løkka til slutt (D1).
- **Status:** rettet i `0f59a92`, må sjekkes i nettleser

### SAM-02: «Se over og lever» bare på siste spørsmål

- **Type:** forbedring (utseende)
- **Skjermbilde:** S9 (quiz og øving)
- **Alvorlighet:** mindre
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Etter D4 A (`02d9129`) sto «Se over og lever» som en egen knapp mellom «Forrige» og «Neste» på hvert spørsmål. På mobil gir det tre knapper over hverandre, og knappen trengs ikke før man er ferdig.
- **Forslag:** Vis «Se over og lever» bare på siste spørsmål, der den erstatter «Neste» som hovedknapp. På de andre spørsmålene står bare «Forrige» og «Neste».
- **Ulempe:** Kommer man fra S10 til et ubesvart spørsmål midt i quizen, må man trykke seg fram til siste spørsmål for å komme tilbake til S10. Lenkene i meldingen på S10 virker som før. Christian valgte å godta dette.
- **Status:** rettet i `4a9e136`, må sjekkes i nettleser

### SAM-03: Valgene etter resultatet som brune bokser i én rad

- **Type:** forbedring (utseende)
- **Skjermbilde:** S11 og S12
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Etter D4 B sto «Øv på feil (N)» som en brun knapp, «Ta på nytt» som en lys knapp under, og «Tilbake til notatet» og «Avslutt» som små tekstlenker.
- **Forslag:** Alle valgene som brune bokser ved siden av hverandre.
- **Retting:** Like brede brune bokser i én rad fra `md`. På mobil står de to og to, fordi fire bokser på én rad ikke får plass ved 360 px. Rekkefølgen fra D4 er beholdt.
- **Status:** rettet i `80c60c2`, må sjekkes i nettleser

### SAM-04: «Slett emne» og «Endre emnenavn» som bokser

- **Type:** forbedring (utseende)
- **Skjermbilde:** S4 (og S7 for notatet)
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Etter MAG-03/CHR-05 (`36360cd`) sto «Gi nytt navn» og «Slett emne» som små tekstlenker nederst på S4.
- **Forslag:** «Slett emne» som rød boks over «Gi nytt navn», og «Gi nytt navn» kalt «Endre emnenavn», som en boks på samme måte.
- **Retting:** «Slett emne» er en rød boks (`bg-error`), og under den står «Endre emnenavn» som brun boks. Den er fortsatt en `<details>` som åpner skjemaet uten JavaScript. For at emne og notat skal ha samme mønster og samme type ord (D5), heter knappen på S7 «Endre notatnavn», med samme brune boks. Dette erstatter ordvalget «Gi nytt navn» fra MAG-03.
- **Status:** rettet i `0e029e1`, må sjekkes i nettleser

### SAM-05: «Last opp» hvit og over meldingen om KI-tjenesten

- **Type:** forbedring (utseende)
- **Skjermbilde:** S5/S6
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Etter MAG-04 var både «Velg fil» og «Last opp» brune, og meldingen om at innholdet sendes til en ekstern KI-tjeneste sto mellom dem.
- **Retting:** «Last opp» er en hvit knapp (som «Forrige») rett under filvalget, med statusen og fremdriften under. Meldingen om KI-tjenesten (FR-8) står nederst i skjemaet.
- **Status:** rettet i `84ab622`, må sjekkes i nettleser

### SAM-06: Sauen i flisen for emnets dekningsgrad

- **Type:** forbedring (utseende)
- **Skjermbilde:** S4
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Dekningsgraden for hele emnet sto bare som et tall i den mørke flisen, uten reiseruten med sauen (jf. SAM-01).
- **Retting:** Flisen har reiseruten med sauen under prosenten. I den mørke flisen er veien, streken og flagget lyse (`ink-inverse`), og sauen har lys ballong fra før.
- **Status:** rettet i `67dceee`, må sjekkes i nettleser

### SAM-07: «Logg ut» som «Tilbake» og «Meny»

- **Type:** forbedring (utseende)
- **Skjermbilde:** toppfeltet (alle sider etter innlogging)
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** «Tilbake» og «Meny» hadde ramme, mens «Logg ut» var en understreket tekst i en lysere farge.
- **Retting:** «Logg ut» har samme ramme, størrelse og farge som «Tilbake» og «Meny». Den er fortsatt en POST-knapp.
- **Status:** rettet i `115bc7f`, må sjekkes i nettleser. Se også MAR-09/MAR-10 (toppfeltet ved 320 px og 200 %), som ikke er rettet

### SAM-08: «Notater og quizer» over «Øv på feil» på S4

- **Type:** forbedring (utseende)
- **Skjermbilde:** S4
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Etter story 7.2 sto seksjonen «Øv på feil» for hele emnet over «Notater og quizer».
- **Retting:** Rekkefølgen på S4 er nå: tallflisene, «Notater og quizer» (med «Last opp notat» og notatkortene), «Øv på feil», og nederst «Slett emne» og «Endre emnenavn».
- **Endret 3.12 (tilbakemelding fra Magnus):** Overskriften «Notater og quizer» vises ikke lenger, fordi den var nesten lik emnenavnet. Den står igjen for skjermleser (`sr-only`) og navngir seksjonen med «Last opp notat» og notatkortene. Rekkefølgen er den samme. Se [spec-s4-uten-synlig-overskrift-notater-og-quizer.md](../spec-s4-uten-synlig-overskrift-notater-og-quizer.md).
- **Status:** rettet i `890c74a`. Sjekk rekkefølgen i nettleser, med og uten notater

### SAM-09: «Vis N påbegynte til» som hvit boks

- **Type:** forbedring (utseende)
- **Skjermbilde:** S3
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Knappen som åpner resten av «Fortsett der du slapp» (CHR-01), var bare fet tekst.
- **Retting:** Den er en hvit boks med ramme, som «Last opp» og «Forrige». Full bredde på mobil.
- **Status:** rettet i `a089578`, må sjekkes i nettleser

### SAM-10: «Fortsett der du slapp» som én boks

- **Type:** forbedring (utseende)
- **Skjermbilde:** S3
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Faktisk:** Hvert påbegynte forsøk var et eget kort, og «Vis N påbegynte til» sto under kortet.
- **Retting:** Hele seksjonen er én boks. Det siste forsøket står øverst, og under en strek står «Vis N påbegynte til». De andre forsøkene vises i samme boks, med en strek mellom hver. «Fortsett quizen» og «Vis N påbegynte til» er like store (224 × 44 px).
- **Status:** rettet i `cdb9aea`, må sjekkes i nettleser

### SAM-11: Strek under overskriftene

- **Type:** forbedring (utseende)
- **Skjermbilde:** alle sider, og emnekortene på S3
- **Alvorlighet:** kosmetisk
- **Dato:** 30.11.2026, Christian, testmodus
- **Retting:** En strek på 2 px i latte (`accent`) under `h1` og `h2` i innholdet, og under emnenavnene på S3. Ikke under «Spørsmål N av M» på S9 eller skjulte overskrifter. Streken er pynt og har ikke kontrastkrav.
- **Status:** rettet i `cdb9aea`, må sjekkes i nettleser
