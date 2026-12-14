# Refleksjonsrapport - Programmering med KI

## 1. Gruppeinformasjon

**Gruppenavn:** G82 - «Pusher 30»

**Gruppemedlemmer:**
- Magnus Gjerstad - 251647, magnus.gjerstad@himolde.no
- Christian Rogne Bull - 231833, chbul5469@himolde.no / christian.r.bull@himolde.no
- Martin Gomnæs Skjerven - 261813, maskj9635@himolde.no

**Dato:** 15.12.2026

---

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

Vi har laget FåreQuiz, en nettapp for å studere pensum. Brukeren laster opp forelesningsnotater, og en KI-modell (Claude Sonnet 5.5) lager quizer i tre vanskelighetsgrader. Notater kan lastes opp som PDF, DOCX, PowerPoint, bilde eller som mange filer samtidig i en ZIP-fil. Notatene ordnes i emner, og hvert notat får et sammendrag og en begrepsliste.

Spørsmål man svarer feil på, havner i en feilbank. Med «Øv på feil» kan man øve på dem for ett notat eller et helt emne. Appen viser også dekningsgraden, altså hvor godt man kan stoffet, som en sau i luftballong på vei mot et flagg. I testmodus bruker appen lagrede svar i stedet for KI-modellen, så sensor kan kjøre den uten API-nøkkel.

### 2.2 Arbeidsmetodikk

Gruppa består av Magnus Gjerstad, som er maskiningeniør og jobber fulltid i Bergen, Martin Gomnæs Skjerven, som er innkjøpsrådgiver for Modum kommune, jobber fulltid og har ett barn, og Christian Rogne Bull, som er profesjonell ishockeyspiller i Hamar. Derfor har vi organisert arbeidet gjennom meldinger og møter i Teams.

Alle tre hadde Claude Pro og brukte Claude Code i VS Code. Alle arbeidsdokumentene fra BMad-prosessen lå bare i repoet på GitHub, og hver av oss har en mappe under `.logs/` der Claude skrev en logg for hver arbeidsøkt.

Vi startet med et møte for å bli kjent og idémyldre om forkunnskaper, forventninger og gjennomføring, og valgte en av oppgavene faglærer foreslo.

Brief, PRD og UX lagde vi med en blanding av individuelt arbeid og møter. Målet var å bli enige og samtidig få frem flest mulig idéer. Først laget hver av oss et eget utkast gjennom «intervjuer» med BMad-agentene, for eksempel `brief-v2-magnus.md`. Så slo vi utkastene sammen i et Teams-møte. Én delte skjerm og snakket med Claude Code, agenten pekte på forskjeller og konflikter, vi diskuterte oss frem til løsninger, og agenten skrev et felles dokument. Agentene jobbet ikke helt strukturert med utkastene. Noen ble slettet, og noen ganger lagde agenten egne dokumenter for endringer, som `epics-christian.md`.

Da vi kom til build, jobbet vi i skift. Hver hadde sine kvelder der vi fulgte med på agentene og svarte på spørsmålene deres. Etter første build testet vi hver for oss og slo funnene sammen i et møte 29.11, der vi tok seks beslutninger (D1–D6). Endringsforslagene ga en ny build-fase.

### 2.3 Teknologi og verktøy

- **Frontend:** Django-maler med Tailwind CSS v4 og litt HTMX og JavaScript
- **Backend:** Python 3.14 og Django 5.2
- **Database:** SQLite
- **KI-verktøy:** Claude Code (Opus, Sonnet og Haiku) med BMad, og Claude Sonnet 5.5 i appen via Anthropics SDK
- **Andre verktøy:** VS Code, Git og GitHub, GitHub Actions, uv, ruff, Playwright, axe-core og Teams

I gruppemøtet 11.11 valgte vi Django foran FastAPI/Flask og Next.js. Django har innlogging og tilgangskontroll innebygd, mens de andre ville krevd at vi bygget dette selv. SQLite krever ingen databaseserver, så appen kan kjøres rett etter kloning.

### 2.4 Utviklingsfaser

**Fase 1: Planlegging**

Fra september til midten av november fulgte vi BMad-stegene: product brief, brief v2, PRD, UX-design, arkitektur, epics og stories (28 stories i seks epics) og sprint planning. Nesten alt ble gjort i samtale med en BMad-agent som stilte spørsmål og foreslo løsninger. Arkitekturen ble skrevet som 22 faste regler som alle agentene måtte følge, og fire gjennomgangsagenter sjekket den før den ble godkjent.

**Promptene** og resultatene ligger i sesjonsloggene i [`.logs/`](.logs/), med én fil per arbeidsøkt, og i BMad-dokumentene under [`_bmad-output/`](_bmad-output/).

**Fase 2: Utvikling**

Fra 20. november bygget vi hver story med `bmad-build`. Agenten skrev en spec som vi godkjente, implementerte den, og lot så tre uavhengige agenter gå gjennom koden før commit.

Etter første build testet vi manuelt. Rett etterpå syntes vi UX-en var rotete og stygg, så vi satte opp en designløkke med Playwright:
- Claude tok skjermbilder av alle sidene i fem skjermstørrelser.
- Den ga sidene poeng fra 1 til 5.
- Den endret koden og gjentok til alle sidene hadde minst 4 poeng.

Det fungerte svært bra. Deretter la vi til flere funksjoner, blant annet sletting, navigasjonspanel, ZIP-opplasting og sammendrag. Til slutt gjorde vi en brukertest, en sluttkontroll med skjermleser og zoom, og en klonetest på Windows og Mac. Prosjektet har rundt 460 commits og over 900 automatiske tester.

---

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1: Designet ble fulgt for slavisk**
- **Problem:** Vi lagde `DESIGN.md` og en statisk mockup av dashbordet som vi likte. Agentene fulgte den nesten ord for ord, og sider med annen struktur ble ikke tilpasset godt nok.
- **Løsning:** Designløkka med Playwright, der Claude tok skjermbilder, kritiserte, endret og gjentok. Kravene til universell utforming og testene måtte holde underveis.
- **KI sin rolle:** KI-en skapte problemet ved å følge dokumentene for strengt, men ble en god designkritiker da den fikk se sitt eget resultat.

**Utfordring 2: Innloggingssiden uten stil**
- **Problem:** Etter første build så all tekst på innloggingssiden ut som brødtekst. Vi kunne ikke se hva som var felt, knapper og overskrifter.
- **Løsning:** Malene hadde ingen CSS-klasser, og Tailwind nullstiller nettleserens standardstil, så feltene ble usynlige. Sidene fikk samme stil som resten av appen.
- **KI sin rolle:** Feilen kom fra KI-en, og testene fanget den ikke, fordi de sjekket at sidene virket, ikke hvordan de så ut. Først med skjermbilder ble feilen tydelig for KI-en.

**Utfordring 3: Bilder fra mobilkamera ble avvist**

- **Problem:** Mange mobilkameraer lagrer JPEG i et format som heter MPO. Bildebiblioteket Pillow leser dem ikke som JPEG, så appen ville avvist nettopp de bildene studenter oftest laster opp.
- **Løsning:** Appen godtar nå MPO og bruker det første bildet i fila.
- **KI sin rolle:** Agenten som skrev koden, overså feilen, men to gjennomgangsagenter fant den uavhengig av hverandre. På samme måte ble det oppdaget at testbrukeren kunne slette seg selv.

### 3.2 Samarbeidsutfordringer

Vi hadde ulike tidsplaner og lite tid til overs i travle hverdager. Det løste vi med relativt sjeldne møter, mens loggene og feedbackfilene i repoet gjorde at vi kunne fortsette på hverandres arbeid. Ulempen var at beslutninger noen ganger ble tatt av den som satt med agenten. Da måtte de andre få beskjed i etterkant.

### 3.3 KI-spesifikke utfordringer

Vi opplevde BMad-prosessen som ganske rigid. Den tillater lite avvik fra de opprinnelige dokumentene, og hvis de ikke er vanntette, blir løsningen dårlig. Det er vanskelig å se for seg nøyaktig hvordan en app skal se ut og fungere før man har sett den. En app som kodes strengt ut fra brief og PRD, kan derfor få flere feil enn en app som bygges fra en kortere beskrivelse der KI-en får lov til å avvike mer. BMad ligger langt mot den strenge siden, og feil i dokumentene straffes hardt. I tillegg stoppet agentene når vi nådde bruksgrensen, og i lange økter forsvant detaljer når samtalen ble oppsummert. Loggene hjalp oss med begge deler.

---

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet:**

KI gjør det mulig for personer med visjoner, men uten mye teknisk kunnskap, å lage gode løsninger. Vi kunne aldri laget en så gjennomført app på så kort tid med så lite forkunnskaper. Å generere kode fra naturlig språk er kanskje KI-ens viktigste egenskap. Et eksempel er 6. desember, da sju nye funksjoner ble bygget, gjennomgått og testet på én dag.

**Læring og forståelse:**

KI-en veiledet oss gjennom hele utviklingsprosessen, og vi lærte mye om hvordan man går frem for å lage en app. Det var også nyttig å diskutere arkitektur med agenten og se hvordan valgene påvirker appen, for eksempel Django som én samlet app mot en løsning med Next.js eller FastAPI.

**Kvalitet på koden:**

Koden virket nesten feilfritt fra starten, bortsett fra CSS-feilen på innloggingssiden, men noen åpenbare funksjoner manglet i begynnelsen. KI-en skrev også tester for nesten alt og sjekket universell utforming automatisk.

### 4.2 Begrensninger og ulemper

**Kvalitet og pålitelighet:**

Den dårligste løsningen kom av at BMad tolker dokumentene strengt. Noen logiske avvik fra dem ville nok gitt en bedre løsning totalt sett, men man kan også si at vi ikke var nøye nok da vi lagde dokumentene. CSS-feilen er et annet eksempel. Slike feil fant vi ved å teste selv, med designløkka og med gjennomgangsagentene.

**Avhengighet og forståelse:**

Vi blir naturligvis avhengige av KI når den skriver all koden. Selv om vi bestemte arkitekturen, valgte vi stort sett det KI-en anbefalte. Å være avhengig av KI for selve kodingen er ikke usunt i 2026, fordi KI-verktøy gjør det unødvendig å skrive koden for hånd. Kunnskap om arkitektur er derimot verdt å ha, og læringen hadde kanskje blitt bedre om vi hadde måttet undersøke arkitekturvalgene selv.

**Kreativitet og problemløsning:**

KI lar oss bruke kreativiteten vår raskt. Fellen er at man vil ha en løsning fort og bruker mindre tid på utviklingen. Det er i den tiden man ser for seg løsningen og får eierskap til den. Nå blir det mer som: «Gi meg en løsning som gjør XXX», «Her er løsningen», «Åja, det ble seende sånn ut». Da tenker man mindre over designet og godtar lettere det som kommer, selv om mer tid kanskje ville gitt en bedre løsning.

### 4.3 Sammenligning: Med og uten KI

Uten KI ville eierskapet og kontrollen vært større. Prosjektet ville likevel vært mye vanskeligere og tatt mye lengre tid. Løsningen ville sannsynligvis blitt dårligere, fordi vi ikke hadde hatt tid eller kompetanse til å bygge en komplett løsning selv.

### 4.4 Samlet vurdering

Samlet sett var KI en klart positiv faktor. Den viktigste lærdommen er å lage konteksten KI-en skal bygge ut fra, nøye, og beskrive klart og konkret hvordan ting skal se ut og fungere.

---

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Man er alltid selv fullt ansvarlig for koden. KI er bare et verktøy, og en snekker kan ikke skylde på hammeren hvis huset faller sammen. Derfor må man teste ekstra godt når KI utvikler. Vi godkjente hver spec, lot tre agenter gå gjennom koden og testet appen selv. Den intellektuelle eiendommen tilhører menneskene som bruker KI-agentene.

### 5.2 Transparens

Når KI bare har kodet en app, for eksempel et bilspill, mener vi at man ikke må være åpen om det hvis man ikke vil. Når løsningen bruker KI til å lage innhold for brukeren, slik FåreQuiz gjør, må det derimot opplyses om at innholdet kan være laget av KI. Derfor står det over hver quiz at spørsmålene er laget av KI og kan inneholde feil. KI-bidraget i utviklingen er dokumentert i loggene og i commitene.

Uten slik åpenhet kan brukere stole for mye på innhold som kan være feil, og i en studieapp kan det føre til at noen lærer feil. Det kan svekke tilliten hvis det oppdages senere, og i utdanning kan skjult KI-bruk regnes som fusk. EUs KI-forordning (AI Act) krever i artikkel 50 at man informeres når man samhandler med et KI-system, og at KI-generert innhold merkes. FåreQuiz vurderes som en tjeneste med begrenset risiko, fordi den brukes til egen læring og ikke til vurdering av studenter. Derfor er det tydelig merket at quizene er laget av KI, og at de kan inneholde feil.

### 5.3 Påvirkning på læring og kompetanse

KI-avhengighet gjør at kompetansen handler mer om arkitektur, kreativ tenkning og designvalg enn om koding. Man risikerer å ikke lære å skrive kode selv, og da blir det også vanskeligere å vurdere om KI-ens kode er god. Derfor bør KI brukes til å tenke bedre og til å bli utfordret på egen kompetanse, ikke til å tenke mindre.

### 5.4 Arbeidsmarkedet

Fremtidige IT-jobber vil legge mindre vekt på å skrive kode. Rollene innen arkitektur og design blir viktigere, og den rene koderollen blir mindre viktig. Det gjelder ikke bare IT. Repetitive oppgaver, som bokføring og skriving av tekster og nyhetsartikler, vil i stor grad tas over av KI. KI kan også brukes som søkemotor, slik at det som i dag er en dyr søketjeneste, blir billigere og mer tilgjengelig. Roller som krever dømmekraft og ansvar, blir derfor viktigere. Når utviklere kan jobbe raskere, kan også ondsinnede hackere det, og de får større kapasitet til å angripe systemer. Derfor tror vi utviklerrollen blir mer sikkerhetsorientert.

### 5.5 Datasikkerhet og personvern

Vi delte all data med KI-verktøyene, bortsett fra API-nøkler, som ligger i en `.env`-fil utenfor repoet. Kode og notater kan likevel inneholde informasjon som ikke skal deles. Med personlige abonnementer kan vilkårene tillate at dataene brukes til å trene fremtidige modeller. Det er en risiko for hvem som eier koden og innholdet, og konkurrenters KI-agenter kan indirekte få kunnskap om koden din. Appen sender også brukernes notater til Anthropic, og det står i personvernerklæringen.

---

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

Før KI hadde man alltid en person som hadde skrevet koden, husket den og kunne knytte en feil til en bestemt del av den. KI-ens kontekst fungerer ikke helt på samme måte. I lange økter blir den komprimert, litt som når en utvikler gradvis glemmer, og neste økt starter uten hukommelse. Arkitekturreglene, specene og loggene våre ble derfor prosjektets hukommelse. På den andre siden bruker en KI-agent mye kortere tid enn et menneske på å finne en feil ut fra en beskrivelse.

### 6.2 Standarder og beste praksis

Ikke nødvendigvis. KI lager den koden den tror mest sannsynlig oppfyller prompten. Spesifikke industristandarder følges ikke automatisk, men generell beste praksis finnes delvis i løsningene. Gir man KI-en standardene som kontekst, følger den dem lettere, men det er ingen garanti. Vi ga for eksempel KI-en kravene til universell utforming (WCAG), men fant likevel feil manuelt som de automatiske testene ikke fanget, for eksempel en feilmelding som skjermleseren ikke leste opp.

### 6.3 Fremtidig utvikling

- Deres anbefalinger for hvordan man bør bruke KI i utviklingsprosesser

Vi anbefaler at kontekst og prompter lages nøye, og at man legger tid og energi i prosjektet selv om det er KI som skriver koden. Et grundig forarbeid er spesielt viktig med et strengt rammeverk som BMad. Det er veldig nyttig hvis man vet hvordan løsningen skal være fra starten. Er retningen ikke helt klar, kan man heller jobbe iterativt, med prompter som bare lager noen få deler av løsningen om gangen, slik at man ser løsningen vokse frem.

---

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

1. **Forarbeidet bestemmer resultatet.** Med BMad blir appen aldri bedre enn dokumentene den bygges fra.
2. **KI-en må få se sitt eget resultat.** Designløkka, der Claude tok skjermbilder og forbedret, var et av de mest effektive grepene i prosjektet.
3. **Uavhengig gjennomgang fanger feil** som agenten som skrev koden, overså.
4. **Skriv ting ned.** Loggene og arkitekturreglene holdt prosjektet sammen på tvers av personer og agenter.

### 7.2 Hva ville dere gjort annerledes?

- **Tekniske valg:** Vi ville valgt Django og SQLite igjen, men satt opp designløkka fra første story.
- **Bruk av KI:** Vi ville tegnet sidene på papir eller i PowerPoint før vi skrev dokumentene, og bygget en enkel første versjon tidlig for å se den før kravene ble låst.
- **Samarbeid og organisering:** Vi ville hatt faste møtetidspunkter og tydeligere regler for hvem som kan endre gruppebeslutninger.

### 7.3 Anbefalinger

- **Råd om effektiv bruk av KI:** Vit hva du vil ha før du starter, og la KI-en se og vurdere sitt eget resultat.
- **Fallgruver å unngå:** Ikke velg et strengt rammeverk hvis dere ikke vet hva dere vil ha, og ikke godta resultatet bare fordi det kom raskt.
- **Beste praksis dere oppdaget:** Logg hver økt, godkjenn specen før KI-en bygger, og la tester kjøre ved hver push.

### 7.4 Personlig refleksjon (individuelt)

**Magnus Gjerstad:**

Jeg startet ikke dette emnet helt fra null. Før 2022 programmerte jeg en god del enkle ting. Etter at ChatGPT kom og endret bransjen, har jeg vibe-kodet flere apper, og jeg har deltatt i NM i AI. Jeg trodde derfor jeg visste hva jeg kunne forvente.

Derfor ble jeg skuffet etter den første build-runden. Appen virket, men UX-en var rotete og stygg, og det var ikke den kvaliteten jeg var vant til fra tidligere vibe-kodede prosjekter, selv om de ble laget uten BMad. Jeg tror grunnen var at vi brukte BMad uten å vite godt nok fra starten hva vi ville ha. Når jeg vibe-koder, ser jeg resultatet hele tiden og retter kursen underveis. Med BMad låste vi kursen tidlig og så resultatet først til slutt.

Det jeg lærte mest av, var designløkka. Jeg foreslo at Claude skulle ta skjermbilder med Playwright, kritisere layouten som en UX-designer, endre koden og gjenta. På noen få runder gikk appen fra noe jeg var skuffet over til noe jeg er fornøyd med. KI fungerer best når den kan se resultatet av sitt eget arbeid.

Selv om jeg synes BMad er for strengt med mindre man vet nøyaktig hva man vil ha, har jeg sett verdien av struktur. Da jeg bygget ZIP-opplastingen og flere nye funksjoner mot slutten, var det arkitekturreglene og testene som gjorde at alt passet inn uten å ødelegge noe.

Det jeg tar med meg, er at jeg må ha en tydelig idé om hva jeg vil ha. KI kan skrive koden, men den kan ikke vite hva jeg ser for meg hvis jeg ikke har tenkt det gjennom selv. Neste gang vil jeg velge rammeverk etter hvor klar idéen er: iterativt hvis den er uklar, og strengt som BMad hvis den er klar.

**Christian Rogne Bull:**

Jeg kom inn i dette emnet uten særlig erfaring med programmering. KI hadde jeg brukt en del, både på skolen og ellers, men bare til å stille spørsmål og få svar. Jeg hadde aldri brukt KI til å lage noe. Å bygge en hel app sammen med en KI-agent var derfor helt nytt for meg.

Det som overrasket meg mest, var hvor lang tid det tar. Jeg trodde at når planen først var på plass, ville appen nesten lage seg selv. Etter den første builden virket appen, men det var overraskende mange små ting som måtte endres, både i utseendet og i hvordan ting fungerte. Samtidig ble jeg overrasket over hvor enkelt det er å komme i gang. BMad gjør at man kan følge stegene ett for ett, fra brief og PRD til arkitektur, epics og stories, uten å vite på forhånd hvordan en app bygges.

Jeg lærte mest av to ting. Den første var kvelden 25. november, da jeg bygde ti stories etter hverandre, fra quizgenereringen til «Øv på feil». Da så jeg hvordan planleggingen betalte seg: hver story hadde akseptansekriterier og tester, og agenten kunne jobbe seg gjennom dem mens jeg fulgte med og svarte på spørsmålene. Den andre var brukertesten. Jeg testet appen med tre personer som aldri hadde sett den. De løste alle oppgavene, men fant likevel fem ting vi ikke hadde sett selv, for eksempel at knappen «Vis riktige svar» ble forstått helt annerledes enn vi hadde ment. Over 900 automatiske tester var grønne, men ingen av dem kunne fortelle oss hvordan en ny bruker leser en knapp. Det viste meg at testing med ekte brukere ikke kan erstattes.

At KI-en misforstår meg, synes jeg ikke er så problematisk. Da vi rettet funnene fra brukertesten, tolket agenten ett av dem annerledes enn jeg mente, og det tok to runder før det ble riktig. Løsningen var bare å være tydeligere i neste melding. Det vanskeligste var heller samarbeidet i gruppa: å få oss til å tenke likt om hva appen skulle være, og å finne tid til møter når alle tre har jobb eller trening ved siden av. GitHub fungerte derimot veldig bra. Alle kunne jobbe på sine kvelder og se hva de andre hadde gjort. Det eneste problemet var når to begynte på det samme.

Jeg føler at jeg forstår koden appen består av relativt godt, selv om jeg ikke har skrevet den selv. Jeg kontrollerte arbeidet ved å be agenten vise meg konkrete eksempler på hvordan ting så ut før og etter en endring, for eksempel med skjermbilder, før jeg godkjente at noe ble lagret. Da kunne jeg vurdere resultatet selv i stedet for å stole blindt på at koden gjorde det den skulle.

Jeg tar med meg at dette har vært en kul og lærerik prosess. Jeg har gått fra å bruke KI som et oppslagsverk til å bruke den som en medarbeider som bygger ting, og jeg har lært at det fortsatt er jeg som må bestemme hva som skal lages, og sjekke at det ble riktig. Jeg kommer absolutt til å bruke KI videre, både i studiene og i jobb.

**Martin Gomnæs Skjerven:**

Jeg kunne ingenting om programmering da jeg begynte i dette emnet, så jeg var spent på hvordan det skulle gå. Ville jeg i det hele tatt forstå det vi bygde? Akkurat det har jeg kanskje lært mest av.

Det som overrasket meg mest, var at det var mye enklere å designe siden enn jeg trodde. Vi hadde designregler og en prototype, og plutselig hadde vi noe som så ut og virket som en app. Jeg har også vært heldig med gruppa. De andre var flinke, og jeg lærte mye av å jobbe med dem. Jeg hadde trodd det skulle bli vanskeligere å samarbeide med folk jeg ikke kjente, men det gikk fint. Vi hadde felles dokumenter, faste møter og klare roller, og når noe tok tid, klarte vi å ta vare på hverandre.

KI hjalp mye, men ikke alltid. Den brukte ofte lengre tid på å skjønne hva jeg mente enn jeg hadde ventet. Misforståelsene kom gjerne når jeg var for vag. Jeg måtte rett og slett vite hva jeg vil ha før jeg spør.

Jeg har også lært at ting må testes, spesielt når det gjelder universell utforming. Jeg hadde aldri tenkt over hvordan en skjermleser oppfatter en side. Da vi testet med VoiceOver og zoom, fant vi ting som så helt riktige ut, men som var vanskelige å bruke.

Skulle jeg begynt på nytt, ville jeg satt av enda mer tid, særlig i starten, og blitt bedre kjent med kravene før vi begynte å bygge. Vi brukte BMad, som gir god struktur i et skoleprosjekt. Utenfor skolen ville jeg nok ikke brukt den, fordi det er mye arbeid før man ser noe som virker, og lite rom for å endre underveis.

Det jeg tar med meg, er at jeg nå vet mer om hvordan en app bygges. Og at jeg kan hoppe rett inn i noe selv om jeg ikke kan det fra før. Det var sånn jeg kom i gang denne gangen, og det kommer jeg til å gjøre igjen.

---

## 8. Vedlegg

**GitHub-repository:** https://github.com/IBE160-2026/G82-bull-knold-skjerven

**Skjermbilder** (tatt med Playwright i testmodus, med testbrukerens eksempeldata):

*Figur 1: Emnesiden med navigasjonspanelet, dekningsgraden og «Øv på feil».*

![Emnesiden i FåreQuiz](docs/refleksjon/1-emneside.png)

*Figur 2: Et quizspørsmål, med fremdriften som en sau i luftballong og merking av at spørsmålet er laget av KI.*

![Et quizspørsmål i FåreQuiz](docs/refleksjon/2-quiz.png)

*Figur 3: Resultatsiden, med riktig svar og begrunnelse for feil svar.*

![Resultatsiden i FåreQuiz](docs/refleksjon/3-resultat.png)

**Annen dokumentasjon:**
- [README.md](README.md): installasjon, testmodus og nødvendige nøkler (`ANTHROPIC_API_KEY` i `.env`, som ikke ligger i repoet)
- [PRD](_bmad-output/planning-artifacts/prds/prd-G82-bull-knold-skjerven-2026-11-11/prd.md) og [arkitektur](_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md)
- [Samlet testfeedback](_bmad-output/implementation-artifacts/manuell-test/test_feedback_samlet.md) og [designloggen](_bmad-output/implementation-artifacts/designlokke/designlogg.md)
- [Sesjonslogger med prompter](.logs/)

---

**Ordantall:** Ca. 3870 ord

