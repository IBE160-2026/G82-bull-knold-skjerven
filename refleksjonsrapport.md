# Refleksjonsrapport - Programmering med KI

> ⚠️ **MERKNAD TIL GJENNOMGANG (Magnus):**
> - Hjelpetekstene fra malen står med vilje under hver overskrift. Det gjelder punktlistene med spørsmål, for eksempel «Hvordan påvirker KI-generert kode langsiktig vedlikehold?». **De skal stå til rett før innlevering. Da fjernes alle hjelpetekstene og alle merknadene som denne.**
> - Merknader merket «MERKNAD TIL GJENNOMGANG» er punkter som Martin og Christian, og agentene deres, bør se ekstra nøye på.
> - Christian og Martin skriver hver sin del i 7.4.

## 1. Gruppeinformasjon

**Gruppenavn:** G82 - «Pusher 30»

**Gruppemedlemmer:**
- Magnus Gjerstad - 251647, magnus.gjerstad@himolde.no
- [Navn 2] - [Student-ID/E-post]
- [Navn 3] - [Student-ID/E-post]

> ⚠️ **MERKNAD TIL GJENNOMGANG:** Christian og Martin fyller inn navn, studentnummer og e-post. Bunnteksten i appen staver navnet «Martin Gomnæs Skjerven», mens 2.2 sier «Glomnæs». Martin sjekker hvilken skrivemåte som er riktig.

**Dato:** 15.12.2026

---

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

I prosjektet har vi laget FåreQuiz, en nettapp for å studere pensum. Brukeren laster opp forelesningsnotater som PDF, DOCX, PowerPoint eller bilde. Det går også an å laste opp mange notater samtidig i en ZIP-fil. En KI-modell (Claude Sonnet 5.5) lager deretter quizer med flervalgsspørsmål i tre vanskelighetsgrader. Notatene ordnes i emner, og appen lager et kort sammendrag og en begrepsliste for hvert notat.

Spørsmål brukeren svarer feil på, havner i en feilbank. Med «Øv på feil» kan brukeren øve på dem for ett notat eller for et helt emne. Et spørsmål forsvinner fra feilbanken først når brukeren har svart riktig på det to ganger på rad. Appen viser også dekningsgraden per notat og per emne, altså hvor godt brukeren kan stoffet. Den vises som en sau i luftballong som er på vei mot et flagg.

Appen har en testmodus som bruker lagrede svar i stedet for å kalle KI-modellen. Dermed kan sensor kjøre den uten API-nøkkel, og den har også en testbruker med eksempeldata.

### 2.2 Arbeidsmetodikk

[Beskriv hvordan dere organiserte arbeidet]
- Hvordan fordelte dere oppgaver?
- Hvilke verktøy brukte dere for samarbeid og hvordan det fungerte? (f.eks. Git, og Teams)
- Hvordan brukte dere KI-verktøy i prosessen?

Gruppa består av tre personer. Magnus Gjerstad er maskiningeniør og jobber fulltid i Bergen. Martin Glomnæs Skjerven er rådgiver i Hønefoss, jobber fulltid og har to barn. Christian Rogne Bull er profesjonell ishockeyspiller i Hamar. Vi bor langt fra hverandre og har lite ledig tid, så vi har organisert arbeidet gjennom meldinger og møter i Teams.

> ⚠️ **MERKNAD TIL GJENNOMGANG:** MARTIN MÅ BEKREFTE opplysningene om seg selv, og CHRISTIAN MÅ BEKREFTE sine.

Alle tre hadde Claude Pro-abonnement og brukte Claude Code i VS Code. Alle arbeidsdokumentene fra BMad-prosessen ligger bare i repoet på GitHub. Det gjelder brief, PRD, UX, arkitektur, epics og stories. Repoet ble dermed både kodebase og felles arbeidsflate. Hver av oss har i tillegg en mappe under `.logs/` der Claude skrev en logg for hver arbeidsøkt: oppgaven, planen, resultatet og åpne punkter.

**Oppstart.** Vi startet med et møte for å bli kjent og idémyldre. Der snakket vi om forkunnskaper, forventninger og hvordan vi skulle gjennomføre prosjektet i praksis, og vi la frem idéer til oppgaven. Vi endte med å velge en av oppgavene faglærer foreslo.

**Individuelle utkast og sammenslåingsmøter.** Vi ville samarbeide og bli enige, men samtidig få frem flest mulig av de individuelle idéene. Derfor lagde vi brief, PRD og UX med en blanding av individuelt arbeid og felles møter. Først snakket hver av oss med BMad-agentene i vår egen Claude Code. Gjennom disse «intervjuene» laget hver av oss sitt eget utkast til dokumentet, for eksempel `brief-v2-magnus.md`. Etterpå holdt vi et Teams-møte for å slå utkastene sammen.

I møtet delte én av oss skjermen og snakket med Claude Code i VS Code. Agenten pekte på forskjeller og konflikter mellom utkastene. Vi diskuterte oss frem til løsninger og skrev dem inn til agenten, og til slutt skrev agenten et felles dokument som BMad brukte videre. Slike møter holdt vi for brief, PRD og UX.

Agentene jobbet ikke helt strukturert med utkastene. Noen utkast ble slettet underveis, og noen ganger lagde agenten egne dokumenter for endringer, for eksempel `epics-christian.md`. Det finnes også to versjoner av UX-designet i repoet, en felles fra 11.11 og Christians fra 15.11.

> ⚠️ **MERKNAD TIL GJENNOMGANG:** (HUSKER IKKE HELT HVILKE ANDRE DOKUMENTER VI HOLDT SLIKE MØTER FOR; KAN HENDE DET VAR FLERE??) *Magnus har svart: brief, PRD og UX.*

**Build i skift.** Da BMad-prosessen kom til build, jobbet vi i skift. Hver av oss hadde faste kvelder der vi fulgte med på agentene som bygget og svarte på spørsmålene de stilte. Siden alt lå i repoet, kunne neste person fortsette der forrige slapp ved å lese loggene og `sprint-status.yaml`.

**Test og ny runde.** Da den første builden var ferdig, testet vi appen hver for oss og skrev funnene inn i hver vår feedbackfil. I et felles møte 29.11 slo vi filene sammen og tok seks beslutninger (D1–D6) om punktene vi var uenige om. Endringsforslagene ga en ny build-fase, og da brukte vi også en automatisk designløkke (se 2.4 og 3.1). Til slutt gjorde vi en brukertest med medstudenter, en sluttkontroll av universell utforming med skjermleser og zoom, og en test der appen ble klonet på nytt på både Windows og Mac.

**Git og GitHub.** Vi brukte branches og pull requests i starten, og GitHub Actions kjørte tester og ruff ved hver push. Mot slutten pushet vi mest rett til `main` for å spare tid. Prosjektet har rundt 460 commits mellom 7. september og 12. desember.

### 2.3 Teknologi og verktøy

[Liste over de viktigste teknologiene og verktøyene dere brukte]

- **Frontend:** Django-maler (HTML) med Tailwind CSS v4 og litt HTMX og JavaScript. Appen virker også uten JavaScript (progressive enhancement).
- **Backend:** Python 3.14 og Django 5.2, med et eget tjenestelag for logikken. Filer leses med pypdf, python-docx, python-pptx og Pillow.
- **Database:** SQLite, én fil i prosjektmappen. Den krever ingen databaseserver, så sensor kan kjøre appen rett etter kloning.
- **KI i appen:** Claude Sonnet 5.5 via Anthropics Python-SDK, med «structured outputs» slik at modellen alltid svarer i et fast JSON-format.
- **KI-verktøy i utviklingen:** Claude Code (Opus, Sonnet og Haiku) med BMad-metoden. Claude Code startet også egne underagenter for implementering og kodegjennomgang.
- **Andre verktøy:** VS Code, Git og GitHub, GitHub Actions, uv (pakkehåndtering), ruff (kodestil), Playwright og axe-core (nettlesertester, skjermbilder og sjekk av universell utforming) og Teams.

**Valg av arkitektur.** I gruppemøtet 11.11 diskuterte vi hvilken stack vi skulle bruke. Valget sto mellom Django, som har innlogging, sesjoner og tilgangskontroll innebygd, og alternativene FastAPI/Flask eller Next.js (React). Med de to siste måtte vi bygget innloggingen selv, og React ville gitt oss enda mer å lære. Vi valgte Django som én samlet app (en «monolitt») med SQLite, slik det står i [PRD-addendumet](_bmad-output/planning-artifacts/prds/prd-G82-bull-knold-skjerven-2026-11-11/addendum.md). Senere ble arkitekturen skrevet med `bmad-architecture`, som 22 faste regler (AD-1 til AD-22) som alle agentene måtte følge.

### 2.4 Utviklingsfaser

[Beskriv de ulike fasene i utviklingen]

**Fase 1: Planlegging (september–midten av november)**
- [Hva gjorde dere i denne fasen?]
- [Hvordan brukte dere KI her? Husk å lagre promptene deres! Inkluder ALLE stegene dere gjorde.]

Vi fulgte BMad-stegene i rekkefølge, og nesten alle stegene ble gjort i samtale med en BMad-agent i Claude Code:

1. **Product brief** (16.09). Første versjon, med tilbakemelding fra faglærer 06.10.
2. **Brief v2** (26.–28.10). Hver lagde sitt eget utkast, og så slo vi dem sammen i et møte.
3. **PRD** (11.11). Laget på samme måte, med individuelle utkast og et sammenslåingsmøte. Samme dag valgte vi teknologi.
4. **UX-design** (11.11 og 15.11). Vi laget `DESIGN.md` for utseende og `EXPERIENCE.md` for oppførsel, og i tillegg statiske HTML-mockups av de viktigste sidene.
5. **Arkitektur** (15.11). Christian kjørte `bmad-architecture`. Fire uavhengige gjennomgangsagenter sjekket arkitekturen før den ble godkjent.
6. **Epics og stories** (16.11). Arbeidet ble delt i seks epics med til sammen 28 stories (og en sjuende epic med tre stories etter feedbackmøtet).
7. **Sprint planning** (20.11). Planen ble lagret i `sprint-status.yaml`.

KI-en stilte spørsmålene, og vi svarte. Den foreslo også mange løsninger som vi godtok eller endret.

**Promptene** er lagret på to steder:
- Sesjonsloggene i [`.logs/`](.logs/) har én fil per arbeidsøkt med oppgaven slik vi ga den, planen agenten la og resultatet.
- BMad-dokumentene under [`_bmad-output/`](_bmad-output/) viser hva som kom ut av hvert steg. Der ligger også beslutningslogger (`.memlog.md`) og gjennomgangsrapporter.

**Fase 2: Utvikling (20. november–12. desember)**
- [Hva gjorde dere i denne fasen?]
- [Hvordan brukte dere KI her? Husk å lagre promptene deres! Inkluder ALLE stegene dere gjorde.]

1. **Build per story** (20.–26.11). Hver story ble bygget med `bmad-build`. Agenten skrev først en spec, som vi godkjente. Deretter implementerte den, og så gikk tre uavhengige gjennomgangsagenter gjennom koden:
   - en som leter etter feil uten å kjenne bakgrunnen (Blind Hunter)
   - en som leter etter spesialtilfeller (Edge Case Hunter)
   - en som sjekker at alt er testet (Verification Gap)

   Funnene ble sortert og rettet før commit.
2. **Manuell test** (26.–29.11). Hver av oss testet appen og skrev funn i egne feedbackfiler (MAG-, CHR- og MAR-punkter).
3. **Feedbackmøte** (29.11). Vi slo sammen funnene og tok beslutningene D1–D6. Endringer i kravene ble gjort med `bmad-correct-course`.
4. **Designløkke** (1.–3.12). Rett etter den første builden syntes vi UX-en var rotete og litt stygg, så vi satte opp en testløkke med Playwright (se 3.1, utfordring 1):
   - Claude tok skjermbilder av alle sidene i fem skjermstørrelser.
   - Den ga hver side poeng fra 1 til 5 på hierarki, lesbarhet, knapper og felt, plass, riktig informasjon og konsistens.
   - Den endret koden, kjørte testene og tok nye bilder, og gjentok dette til alle sidene hadde minst 4 poeng.

   Det fungerte svært bra. Snittet steg fra rundt 2–3,5 til over 4 på de svakeste sidene.
5. **Nye funksjoner** (3.–6.12):
   - sletting av notater og quizer
   - navigasjonspanel med søk
   - ZIP-opplasting
   - sammendrag og begrepsliste
   - PowerPoint og bilder
   - endring av passord og sletting av konto
6. **Sluttkontroll og levering** (7.–12.12):
   - brukertest med medstudenter
   - sluttkontroll med VoiceOver, NVDA og zoom
   - test av KI-kvaliteten på 150 genererte spørsmål
   - README og klonetest på Windows og Mac
   - personvernerklæring og brukervilkår

Testene ble kjørt hele veien. Ved levering har prosjektet over 900 automatiske tester.

---

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

[Beskriv 2-3 konkrete tekniske problemer dere møtte]

**Utfordring 1: Designet ble fulgt for slavisk**
- **Problem:** I UX-fasen lagde vi `DESIGN.md` og en statisk mockup av dashbordet som vi likte godt. Agentene fulgte denne malen nesten ord for ord. Sidene med en annen struktur, som skjemaer, resultatsider og tomme sider, ble derfor ikke tilpasset godt nok. Resultatet virket rotete, og flere sider lignet ikke resten av appen.
- **Løsning:** Vi satte opp den automatiske designløkka med Playwright som er beskrevet i 2.4. Claude tok skjermbilder i fem størrelser, kritiserte layouten som en UX-designer, endret koden og gjentok dette. Løkka hadde faste rammer: kravene til universell utforming skulle holde, kontrasten skulle være minst 4,5:1, funksjonaliteten skulle være uendret, og alle testene skulle være grønne. En av oss godkjente forslagene for hver gruppe av sider.
- **KI sin rolle:** KI-en både skapte og løste problemet. Den fulgte dokumentene for strengt, men når den fikk se sitt eget resultat, ble den en god designkritiker.

> ⚠️ **MERKNAD TIL GJENNOMGANG:** Magnus skrev «en design.md som var et statisk dashboard (?)». Repoet har både DESIGN.md og statiske HTML-mockups (`ux-designs/.../mockups/` og `prototype/`). Sjekk at beskrivelsen over stemmer.

**Utfordring 2: Innloggingssiden uten stil**
- **Problem:** Etter den første builden virket det som om CSS-en på innloggingssiden hadde feilet helt. All teksten så ut som brødtekst, og vi kunne ikke se hva som var felt, knapper og overskrifter. Registreringssiden, vilkårssiden og personvernsiden hadde samme problem.
- **Løsning:** Designløkka fant årsaken. Malene fra den første storyen hadde ingen CSS-klasser, og Tailwind nullstiller nettleserens standardstil. Feltene ble derfor usynlige. Sidene fikk samme kort, felt og knapper som resten av appen, og innloggingsskjemaet ble flyttet øverst (PR #18).
- **KI sin rolle:** Feilen kom fra KI-en, og testene fanget den ikke, fordi de bare sjekket at sidene virket, ikke hvordan de så ut. Det var først da KI-en fikk se skjermbilder at den forsto feilen.

**Utfordring 3: Bilder fra mobilkamera ble avvist**

> ⚠️ **MERKNAD TIL GJENNOMGANG:** Denne utfordringen er skrevet av Claude ut fra loggene. Christian eller Martin kan gjerne bytte den ut med noe de selv husker som en teknisk utfordring.

- **Problem:** Da vi la til støtte for bilder av notater, skulle appen godta JPEG og PNG. Mange mobilkameraer lagrer bilder som en variant av JPEG som heter MPO, der flere bilder ligger i samme fil. Bildebiblioteket Pillow leser slike filer som MPO og ikke som JPEG, så koden ville avvist bilder tatt med mobilen. Det er nettopp den typen bilder en student oftest laster opp.
- **Løsning:** Appen godtar nå MPO og bruker bare det første bildet i fila. Samtidig la vi til håndtering av 16-bits bilder, CMYK og gjennomsiktighet, med tester for hvert tilfelle.
- **KI sin rolle:** Agenten som skrev koden, overså feilen. To av gjennomgangsagentene (Blind Hunter og Edge Case Hunter) fant den uavhengig av hverandre og ga den høy prioritet. KI-en både lagde feilen og fant den. Det viser hvorfor det er nyttig å la flere uavhengige agenter se over koden. Et lignende funn var at testbrukeren sensor skal logge inn med, kunne slette seg selv. Det ble også fanget i gjennomgangen.

### 3.2 Samarbeidsutfordringer

[Utfordringer knyttet til teamarbeid og kommunikasjon]
- [Beskriv utfordringer og hvordan dere løste dem]

Den største utfordringen var at vi hadde ulike tidsplaner og lite tid til overs i travle hverdager. Vi løste det med relativt sjeldne møter, og mye av samarbeidet foregikk gjennom repoet. Loggene i `.logs/`, feedbackfilene og `issues.md` gjorde at vi kunne fortsette på hverandres arbeid uten å møtes. Ulempen var at beslutninger noen ganger ble tatt av den som satt med agenten akkurat da. Ett eksempel er at gruppa først bestemte at notater ikke skulle kunne slettes, men at dette senere ble snudd. Da måtte vi gi beskjed til de andre i etterkant. Vi fikk også noen konflikter i Git når to av oss hadde endret de samme filene samtidig.

### 3.3 KI-spesifikke utfordringer

[Problemer spesifikt knyttet til bruk av KI]
- [f.eks. Feil kode fra KI, misforståelser, inkonsistent kvalitet]
- [Hvordan håndterte dere disse?]

Vi opplevde BMad-prosessen som ganske rigid. Den tillater lite avvik fra de opprinnelige dokumentene, og hvis de ikke er vanntette, blir løsningen dårlig. Det er vanskelig å se for seg nøyaktig hvordan en app skal se ut og fungere før man har sett den. En app som kodes strengt ut fra brief og PRD, kan derfor få flere feil enn en app som bygges fra en kortere beskrivelse, men der KI-en får lov til å avvike mer. Det er en balanse, og BMad ligger langt mot den strenge siden. Feil i dokumentene straffes hardt.

Vi så også andre KI-spesifikke problemer:
- **KI-en tok egne valg som ikke sto i dokumentene.** Den tolket noen ganger krav litt annerledes enn vi mente. Vi håndterte det ved å lese og godkjenne specen før hver build.
- **Bruksgrenser.** Agentene stoppet midt i arbeidet når vi nådde grensen på abonnementet. Da måtte vi fortsette senere fra samme sted.
- **Kontekst som forsvinner.** I lange økter oppsummerer Claude Code samtalen for å få plass. Detaljer kan da forsvinne, så loggene ble viktige for å huske hva som var gjort.
- **Ujevn kvalitet på KI-innholdet i appen.** Vi gikk manuelt gjennom 150 spørsmål som modellen hadde laget, for å sjekke at de var riktige og hentet fra notatet.

---

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

[Reflekter over de positive aspektene]

**Effektivitet og produktivitet:**
- [Hvordan påvirket KI arbeidshastigheten?]
- [Eksempler på oppgaver som gikk raskere]

KI gjør det mulig for personer med visjoner, men uten mye teknisk kunnskap, å lage gode løsninger. Vi hadde aldri klart å lage en så gjennomført app på så kort tid med så lite forkunnskaper. Å generere kode fra naturlig språk er kanskje KI-ens viktigste egenskap. Et konkret eksempel er 6. desember, da sju nye funksjoner ble spesifisert, bygget, gjennomgått av tre agenter og testet på én dag. Uten KI ville hver av dem trolig tatt oss flere dager.

**Læring og forståelse:**
- [Hva lærte dere ved å bruke KI?]
- [Bidro KI til bedre forståelse av konsepter?]

KI-en veiledet oss gjennom hele utviklingsprosessen, og vi lærte mye om hvordan man går frem for å lage en app: fra brief og krav, via design og arkitektur, til stories, tester og levering. Det var også nyttig å diskutere arkitektur med agenten og se hvordan valgene påvirker appen. Et eksempel er valget mellom Django som én samlet app og en løsning med separat frontend i Next.js eller backend i FastAPI. Vi lærte også begreper som tjenestelag, progressive enhancement og universell utforming fordi KI-en forklarte dem når de dukket opp.

> ⚠️ **MERKNAD TIL GJENNOMGANG:** (HVILKE TO ARKITEKTURER DISKUTERTE VI?) *Claude har funnet det i PRD-addendumet fra møtet 11.11: Django mot FastAPI/Flask og Next.js. Se 2.3. Bekreft at dette var diskusjonen dere husker.*

**Kvalitet på koden:**
- [Hvordan påvirket KI kodekvaliteten?]
- [Eksempler på forbedringer KI foreslo]

Selve koden virket nesten feilfritt fra starten, bortsett fra CSS-feilen på innloggingssiden. Det manglet likevel noen åpenbare funksjoner i begynnelsen, for eksempel å kunne slette et notat. KI-en foreslo også mange forbedringer vi ikke hadde tenkt på. Den skrev tester for nesten alt, sjekket universell utforming automatisk og låste innholdet i en øvingsøkt slik at det ikke endrer seg hvis brukeren har appen åpen i to faner.

### 4.2 Begrensninger og ulemper

[Reflekter over de negative aspektene]

**Kvalitet og pålitelighet:**
- [Eksempler på feil eller dårlige løsninger fra KI]
- [Hvordan oppdaget og håndterte dere disse?]

Den dårligste løsningen kom av at BMad tolker dokumentene strengt. Noen logiske avvik fra dem ville nok gitt en bedre løsning totalt sett, men man kan også si at vi ikke var nøye nok da vi lagde dokumentene. CSS-feilen på innloggingssiden er et annet eksempel. Vi oppdaget slike feil ved å teste appen selv og ved å la KI-en se skjermbilder. Gjennomgangsagentene fant feil i koden som den første agenten hadde oversett, for eksempel mobilbildene (MPO) og testbrukeren som kunne slette seg selv.

**Avhengighet og forståelse:**
- [Ble dere for avhengige av KI?]
- [Var det tilfeller hvor KI hindret læring?]

Vi blir naturligvis avhengige av KI når den skriver all koden. Vi bestemte arkitektur og lignende selv, men stort sett valgte vi det KI-en anbefalte. Å være avhengig av KI for selve kodingen er etter vår mening ikke usunt i 2026, fordi KI-verktøy i stor grad gjør det unødvendig å skrive koden for hånd. Kunnskap om arkitektur er derimot verdt å ha. Læringen hadde kanskje blitt bedre hvis vi hadde måttet undersøke arkitekturvalgene selv, i stedet for å få dem forklart og anbefalt.

**Kreativitet og problemløsning:**
- [Påvirket KI deres egen kreativitet?]
- [Eksempler på situasjoner hvor KI begrenset kreativ tenkning]

KI har gitt oss muligheten til å bruke kreativiteten vår raskt. Fellen er at man vil ha en løsning fort, og derfor bruker mindre tid på selve utviklingen. Tiden man bruker på å utvikle noe, er tid der man ser for seg hvordan løsningen skal bli. Den gir eierskap og bygger forholdet til appen. Nå blir det mer som: «Gi meg en komplett løsning som gjør XXX», «Her er løsningen», «Åja, det ble seende sånn ut». Fordi prosessen er så kort, tenker man mindre over hvordan designet burde være, og godtar lettere det som kommer. Med mer tid på løsningen ville man fått dypere refleksjoner og kanskje kommet frem til noe bedre.

### 4.3 Sammenligning: Med og uten KI

[Reflekter over hvordan prosjektet ville vært uten KI]
- Hva ville vært annerledes?
- Hvilke deler av prosjektet ville vært vanskeligere/lettere?
- Ville sluttresultatet vært bedre eller dårligere?

Uten KI ville eierskapet til løsningen vært større. Vi ville også hatt bedre kontroll, fordi vi hadde visst nøyaktig hva hver del av koden gjør. Prosjektet ville likevel vært mye vanskeligere og tatt mye lengre tid. Sluttresultatet ville sannsynligvis også blitt dårligere, fordi vi ikke hadde hatt tid eller kompetanse til å bygge en komplett løsning med innlogging, KI-generering, feilbank, dekningsgrad, universell utforming og over 900 tester. Uten KI hadde vi trolig endt med en enkel prototype.

### 4.4 Samlet vurdering

[Konklusjon: Hvordan påvirket KI sluttresultatet totalt sett?]
- Var KI en netto positiv eller negativ faktor?
- Hva var den viktigste lærdommen om å bruke KI i utviklingsprosessen?

Samlet sett var KI en klart positiv faktor. Den viktigste lærdommen er at man må lage konteksten KI-en skal bygge appen ut fra, nøye. Beskriv klart og konkret hvordan ting skal fungere og se ut. KI-en bygger det man ber om, ikke nødvendigvis det man mener.

> ⚠️ **MERKNAD TIL GJENNOMGANG:** (EKSEMPELET MED TEGNING BØR KANSKJE STÅ ET ANNET STED?) *Claude har flyttet eksempelet med å tegne på papir eller i PowerPoint til 7.2 og 7.3.*

---

## 5. Etiske implikasjoner

> ⚠️ **MERKNAD TIL GJENNOMGANG:** BE MARTIN OM Å SJEKKE DETTE KAPITTELET EKSTRA GODT.

### 5.1 Ansvar og eierskap

- Hvem er ansvarlig for koden når KI har bidratt?
- Hvordan sikrer man kvalitet når KI genererer kode?
- Diskuter spørsmål om opphavsrett og intellektuell eiendom

Man er alltid selv fullt ansvarlig for koden. KI er bare et verktøy. En snekker kan ikke skylde på hammeren hvis huset faller sammen. Derfor må man teste ekstra godt når det er KI som utvikler. Vi sikret kvaliteten på flere måter:
- Vi godkjente specen før hver build.
- Tre uavhengige agenter gikk gjennom koden.
- Over 900 automatiske tester kjørte på hver push.
- Vi testet appen manuelt og gjorde brukertest og sluttkontroll med skjermleser.

Når det gjelder opphavsrett, mener vi at den intellektuelle eiendommen tilhører menneskene som bruker KI-agentene. Det er vi som har bestemt hva appen skal gjøre, tatt valgene og godkjent resultatet. Bunnteksten i appen sier derfor at koden, designet og teksten er opphavsrettslig beskyttet og tilhører oss tre.

### 5.2 Transparens

- Bør det være transparent at KI er brukt?
- Hvordan dokumenterer man KI sin bidrag?
- Hva er konsekvensene av å ikke være åpen om KI-bruk?

Når KI bare har vært brukt til å kode en app, for eksempel et bilspill, mener vi at man ikke må være åpen om det hvis man ikke vil. Sluttbrukeren møter bare et ferdig produkt som utvikleren har ansvaret for. Når løsningen bruker KI til å lage innhold som brukeren ser, slik FåreQuiz gjør, må det derimot opplyses om at innholdet kan være laget av KI. Derfor står det over hver quiz at den er «Laget av KI (Claude Sonnet 5.5). Spørsmålene kan inneholde feil.», og brukeren kan melde fra om spørsmål som er feil eller uklare.

KI-bidraget i utviklingen er dokumentert i sesjonsloggene og i BMad-dokumentene. Hver commit der Claude har bidratt, er merket med `Co-Authored-By: Claude`.

Hvis man ikke er åpen om KI-bruk der det betyr noe, kan brukere stole for mye på innhold som kan være feil. I en studieapp kan det føre til at noen lærer noe som er feil. Det kan også svekke tilliten til tjenesten hvis det blir oppdaget senere. I utdanning kan det å skjule KI-bruk være fusk, og i noen sammenhenger kan det bryte med regler. EUs KI-forordning (AI Act) stiller for eksempel krav om at brukere skal få vite når de møter KI-generert innhold.

> ⚠️ **MERKNAD TIL GJENNOMGANG:** (IDK HVA SOM ER KONSEKVENSENE AV Å IKKE VÆRE ÅPEN) *Avsnittet over er skrevet av Claude. Sjekk at det stemmer og er dekkende, særlig påstanden om AI Act.*

### 5.3 Påvirkning på læring og kompetanse

- Hvordan påvirker KI-avhengighet fremtidig kompetanse?
- Hvilke ferdigheter risikerer man å ikke utvikle?
- Balanse mellom effektivitet og læring

Når man er avhengig av KI, handler kompetansen mer om arkitektur, kreativ tenkning og designvalg enn om å skrive kode. Man risikerer å ikke lære å skrive og lese kode selv, og da blir det også vanskeligere å vurdere om koden KI-en lager, er god. Balansen mellom effektivitet og læring handler derfor om å bruke spart tid på å forstå valgene, ikke bare på å lage mer.

### 5.4 Arbeidsmarkedet

- Hvordan kan utbredt KI-bruk påvirke fremtidige jobber i IT?
- Hvilke roller vil bli viktigere/mindre viktige?
- Deres refleksjoner om fremtidig karriere i en KI-drevet verden

Vi tror fremtidige IT-jobber vil legge mindre vekt på å skrive kode. Rollene innen arkitektur og design blir viktigere, mens den rene koderollen blir mindre viktig. Når utviklere kan jobbe raskere enn før, kan ondsinnede hackere også gjøre det, og de får større kapasitet til å angripe systemer. Derfor tror vi at utviklerrollen vil bli mer sikkerhetsorientert i fremtiden.

### 5.5 Datasikkerhet og personvern

- Hvilke data delte dere med KI-verktøy?
- Potensielle risikoer ved å dele kode og data med KI
- Hvordan skal man tenke på sikkerhet når man bruker KI?

Vi delte all data med KI-verktøyene, bortsett fra API-nøkler. Nøkkelen ligger i en `.env`-fil som Git ignorerer, og repoet har bare en eksempelfil uten ekte nøkkel.

Én risiko er at man med mange abonnementer må godta at dataene brukes til å trene fremtidige modeller, avhengig av innstillingene. Da kan konkurrenters KI-agenter indirekte få kunnskap om hvordan koden din ser ut.

Appen sender i tillegg brukernes notater til Anthropic for å lage quizer. Dette står i personvernerklæringen, og brukeren må godta vilkårene før appen kan brukes. Hvis appen skulle blitt publisert, måtte vi også inngått en databehandleravtale med Anthropic.

Når man bruker KI, bør man tenke på hvilke data som sendes ut, holde hemmeligheter unna konteksten og lese over koden med sikkerhet i tankene. Det gjelder særlig innlogging og tilgangskontroll.

---

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

- Hvordan påvirker KI-generert kode langsiktig vedlikehold?
- Er KI-kode like forståelig som menneskeskrevet kode?
- Utfordringer med å debugge KI-generert kode

Før KI fantes det alltid en person som hadde skrevet koden. Personen husket den og kunne knytte en feil til en bestemt del av koden. Konteksten til en KI fungerer ikke helt på samme måte. I lange økter blir konteksten komprimert, litt slik som en utvikler gradvis glemmer, men ikke helt på samme måte. Neste økt starter uten hukommelse, med mindre noe er skrevet ned. Derfor var arkitekturreglene, specene og loggene våre viktige: de er hukommelsen prosjektet har. På den andre siden bruker en KI-agent mye kortere tid enn et menneske på å finne en feil ut fra en beskrivelse. Koden KI-en skrev for oss, er stort sett ryddig og godt kommentert, men det er mye av den, og ingen av oss kjenner hele kodebasen i detalj.

### 6.2 Standarder og beste praksis

- Følger KI alltid beste praksis og industristandarder?
- Eksempler på hvor KI foreslo utdaterte eller dårlige løsninger
- Viktigheten av å validere KI sine forslag

Ikke nødvendigvis. En KI lager den koden den tror mest sannsynlig vil oppfylle brukerens prompt. Spesifikke industristandarder blir ikke fulgt automatisk, men generelle standarder og beste praksis finnes likevel delvis i løsningene. Man kan gi KI-en standarder som en del av prompten eller som kontekst i prosjektet, og da følger den dem lettere, men det er ingen garanti. Vi ga for eksempel KI-en krav til universell utforming (WCAG), og lot axe-core sjekke dem automatisk. Likevel fant vi feil manuelt som de automatiske testene ikke fanget, for eksempel at feilmeldingen ved innlogging ikke ble lest opp av skjermleseren.

### 6.3 Fremtidig utvikling

- Hvordan tror dere KI vil påvirke programvareutvikling fremover?
- Hvilke ferdigheter blir viktigere for utviklere?
- Deres anbefalinger for hvordan man bør bruke KI i utviklingsprosesser

Mye av dette er besvart over. Vi tror KI vil skrive en stadig større del av koden, og at det blir viktigere å kunne beskrive problemer presist, ta gode arkitekturvalg, vurdere sikkerhet og kontrollere det KI-en lager.

Vi anbefaler at kontekst og prompter lages nøye, og at man legger tid og energi i prosjektet selv om det er KI som skriver koden. Et grundig forarbeid er spesielt viktig når man følger et strengt rammeverk som BMad. BMad er veldig nyttig hvis man vet hvordan løsningen skal være når prosjektet starter. Hvis retningen ikke er helt klar, kan man heller vurdere et mindre strengt rammeverk og jobbe mer iterativt. Da gir man en prompt som bare lager noen få deler av løsningen om gangen, slik at man ser løsningen vokse frem underveis.

---

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

[Liste de 3-5 viktigste tingene dere lærte gjennom prosjektet]

1. **Forarbeidet bestemmer resultatet.** Med et strengt rammeverk som BMad blir appen aldri bedre enn dokumentene den bygges fra. Uklarheter i brief og PRD blir til feil i appen.
2. **KI-en må få se sitt eget resultat.** Testene fant ikke at appen var stygg og rotete. Det gjorde designløkka, der Claude tok skjermbilder, kritiserte og forbedret. Å la KI-en vurdere resultatet visuelt var et av de mest effektive grepene i prosjektet.
3. **Uavhengig gjennomgang fanger feil.** Gjennomgangsagentene fant alvorlige feil som agenten som skrev koden, hadde oversett, for eksempel mobilbilder som ble avvist og en testbruker som kunne slette seg selv.
4. **Skriv ting ned.** Loggene, feedbackfilene og arkitekturreglene gjorde at tre personer med ulike timeplaner, og agenter uten hukommelse, kunne jobbe på samme prosjekt.
5. **Vi er ansvarlige, ikke KI-en.** Alt KI-en lager, må kontrolleres, både koden og innholdet den lager for brukerne.

### 7.2 Hva ville dere gjort annerledes?

[Reflekter over hva dere ville endret hvis dere skulle startet på nytt]

- **Tekniske valg:** Django, SQLite og HTMX fungerte godt, og vi ville valgt det samme igjen. Vi ville satt opp designløkka med skjermbilder fra første story i stedet for etter den første builden. Da hadde stilfeilen på innloggingssiden blitt oppdaget med en gang.
- **Bruk av KI:** Vi ville brukt mer tid på å se for oss appen før vi skrev dokumentene, for eksempel ved å tegne sidene på papir eller i PowerPoint. Da hadde dokumentene vært mer presise, og den strenge BMad-prosessen ville gitt et bedre resultat i første runde. Vi ville også bygget en enkel første versjon tidlig for å se den før vi låste kravene.
- **Samarbeid og organisering:** Vi ville avtalt faste møtetidspunkter tidligere og hatt tydeligere regler for hvem som kan endre gruppebeslutninger. Da hadde vi unngått at beslutninger ble snudd uten at alle visste det.

### 7.3 Anbefalinger

[Deres anbefalinger til andre studenter som skal bruke KI i utvikling]

- **Råd om effektiv bruk av KI:**
  - Vit hva du vil ha før du starter. Tegn sidene, skriv konkret hvordan ting skal fungere, og bruk tid på forarbeidet.
  - La KI-en se og vurdere sitt eget resultat, for eksempel med skjermbilder.
  - Bruk flere uavhengige agenter til å gå gjennom koden.
- **Fallgruver å unngå:**
  - Ikke velg et strengt rammeverk som BMad hvis dere ikke vet hva dere vil ha. Jobb heller iterativt.
  - Ikke godta resultatet bare fordi det kom raskt.
  - Ikke legg API-nøkler i repoet.
- **Beste praksis vi oppdaget:**
  - Skriv logg etter hver økt.
  - Ha én felles fil for testfunn.
  - Ta beslutninger samlet i møter.
  - Godkjenn specen før KI-en bygger.
  - Ha automatiske tester som kjører ved hver push.

### 7.4 Personlig refleksjon (individuelt)

**Magnus Gjerstad:**

Jeg startet ikke dette emnet helt fra null. Før 2022 programmerte jeg en god del enkle ting. Etter at ChatGPT kom og endret hele bransjen, har jeg vibe-kodet flere forskjellige apper, og jeg har deltatt i NM i AI. Jeg trodde derfor jeg visste ganske godt hva jeg kunne forvente av å bygge en app med KI.

Derfor ble jeg skuffet etter den første build-runden. Appen virket, men UX-en var rotete og stygg, og innloggingssiden så nesten ikke ut som en nettside. Det var ikke den kvaliteten jeg var vant til fra tidligere vibe-kodede prosjekter, selv om de ble laget uten BMad. Jeg tror grunnen var at vi brukte BMad uten å vite godt nok fra starten hva vi ville ha. BMad gjør nøyaktig det dokumentene sier, og dokumentene våre var ikke gode nok. Når jeg vibe-koder, ser jeg resultatet hele tiden og retter kursen underveis. Med BMad låste vi kursen tidlig og så resultatet først til slutt.

Det jeg lærte mest av, var designløkka. Jeg foreslo at Claude skulle ta skjermbilder av appen med Playwright, kritisere layouten som en UX-designer, endre koden og gjenta dette. Det fungerte svært bra, og på noen få runder gikk appen fra noe jeg var skuffet over til noe jeg er fornøyd med. For meg viser det at KI fungerer best når den kan se resultatet av sitt eget arbeid, akkurat som en menneskelig utvikler.

Jeg har også lært mye om selve prosessen: hvordan en brief blir til krav, krav til arkitektur, arkitektur til stories og stories til testet kode. Selv om jeg synes BMad er for strengt med mindre man vet nøyaktig hva man vil ha, har jeg sett verdien av struktur. Arkitekturreglene, specene og loggene gjorde at prosjektet holdt sammen selv om tre personer og mange agenter jobbet på det. Da jeg bygget ZIP-opplastingen og de sju nye funksjonene mot slutten, var det nettopp denne strukturen som gjorde at alt passet inn uten å ødelegge det som allerede fantes.

Det jeg tar med meg videre, er at jeg som utvikler i 2026 må ha en tydelig idé om hva jeg vil ha. KI kan skrive koden, men den kan ikke vite hva jeg ser for meg hvis jeg ikke har tenkt det gjennom selv. Neste gang vil jeg velge rammeverk etter hvor klar idéen er. Med en uklar idé vil jeg jobbe iterativt og se resultatet tidlig. Med en klar idé kan et strengt rammeverk som BMad gi et veldig solid resultat.

**[Navn på gruppemedlem 2]:**

[Personlig refleksjon over egen læring og utvikling]

**[Navn på gruppemedlem 3]:**

[Personlig refleksjon over egen læring og utvikling]

---

## 8. Vedlegg

**GitHub-repository:** https://github.com/IBE160-2026/G82-bull-knold-skjerven

**Skjermbilder av applikasjonen:** Bildene er tatt med Playwright i testmodus med eksempeldataene til testbrukeren, i PC-størrelse (1366 × 768).

*Figur 1: Emnesiden med navigasjonspanelet til venstre, dekningsgraden for emnet og notatene, og «Øv på feil» for hele emnet.*

![Emnesiden i FåreQuiz](docs/refleksjon/1-emneside.png)

*Figur 2: Et spørsmål i en quiz. Fremdriften vises som sauen i luftballong på vei mot flagget, og det står over spørsmålet at det er laget av KI.*

![Et quizspørsmål i FåreQuiz](docs/refleksjon/2-quiz.png)

*Figur 3: Resultatsiden etter en quiz. Feil svar vises med riktig svar og begrunnelse, og spørsmålene legges i feilbanken.*

![Resultatsiden i FåreQuiz](docs/refleksjon/3-resultat.png)

**Annen relevant dokumentasjon:**
- [README.md](README.md): installasjon, testmodus og hvilke nøkler som trengs (`ANTHROPIC_API_KEY` i `.env`, som ikke ligger i repoet)
- [PRD](_bmad-output/planning-artifacts/prds/prd-G82-bull-knold-skjerven-2026-11-11/prd.md) og [arkitektur](_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md)
- [Samlet testfeedback med beslutningene D1–D6](_bmad-output/implementation-artifacts/manuell-test/test_feedback_samlet.md)
- [Designloggen fra designløkka](_bmad-output/implementation-artifacts/designlokke/designlogg.md)
- [Sesjonslogger med prompter og resultater](.logs/)

---

**Ordantall:** [Ca. antall ord]

> ⚠️ **MERKNAD TIL GJENNOMGANG:** Uten hjelpetekster og merknader er rapporten ca. 5100 ord, før Christian og Martin har skrevet 7.4. Det er over grensen på 5000 ord. Kutt i 2.4 (fasene), 3.3 og 6.1 før innlevering, og fyll inn ordantallet til slutt.

**Forventet lengde:** 3000-5000 ord (avhengig av gruppestørrelse og prosjektets kompleksitet)
