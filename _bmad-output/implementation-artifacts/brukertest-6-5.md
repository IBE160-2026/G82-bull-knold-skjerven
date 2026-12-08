# Brukertest 6.5: medstudenter tester FåreQuiz

Story 6.5. Krav: SM-6, NFR-1, FR-18. Gruppa lar 3–5 medstudenter løse oppgaver fra brukerreisene UJ-1 til UJ-3 uten hjelp. Gruppa noterer hvor de stopper, hva de misforstår og hva de sier. Minst én av dem tar et påbegynt forsøk videre på mobil. Funnene dokumenteres med alvorlighet og blir enten rettet eller ført som åpent punkt med begrunnelse.

Dokumentet har tre deler: forberedelse, gjennomføring og funn. Kopier observasjonsskjemaet én gang per deltaker.

*Oppdatert 2.12.2026 etter designløkka og epic 7: S1b er en vanlig side, «Øv på feil» finnes også for hele emnet (7.2), dekningsgraden teller bare nivåer som er gjort (7.1), og notater kan få nytt navn (7.3). Oppgavene er sjekket mot appen på `main` (`6b641f9`).*

*Prøvekjørt 2.12 (Christian og Claude, Playwright, testmodus): oppgave 1–10 og 12 gikk gjennom fra en tom konto. Det gjelder registrering, S1b, nytt emne, vilkårene før første opplasting, quiz på cirka 11 s og levering. «Ta på nytt» ble avbrutt etter 5 svar og fortsatt på mobil (390 px) via «Fortsett der du slapp», uten vannrett rulling. Videre øving på feil, et JavaScript-notat med `lang="en"`, dekningsgrad og historikk, og nytt navn på notatet. Ingen feil i appen. Prøvekjøringen erstatter ikke testen med ekte deltakere.*

## 1. Forberedelse

### Planlegging

- [x] 3–5 deltakere er spurt. Sett av **40 minutter per deltaker**: cirka 30 minutter til oppgavene og 10 minutter til spørsmålene etterpå og til å nullstille.
- [x] Testen er ferdig senest **9.12**, så det er tid til å rette kritiske funn før fristen 15.12 kl. 15:00.
- [x] Et rolig rom med strøm. Minst én i gruppa kjenner oppsettet og kan rette det hvis serveren stopper.

### Sjekkliste før første deltaker

- [x] Appen er klonet fra `main` og startet etter README-en, med `migrate`. Testmodus er nok, og banneret vises. Med ekte modell må `.env` ha nøkkelen og `TESTMODUS=0`. `seed_testdata` trengs ikke, fordi deltakerne lager egne kontoer.
- [x] Hver deltaker lager sin egen konto, så det blir ingen spor etter forrige deltaker.
- [x] Et lappeark per deltaker med e-post og passord de skal bruke, for eksempel `d1@test.no` og `fare-d1-2026`. Passordet må ha minst 8 tegn. Da kan de logge inn på mobilen i oppgave 7 uten å huske noe, og ingen ekte e-post blir lagret.
- [x] Testdokumentene ligger klare på skrivebordet: `html-struktur-og-semantikk.pdf`, `css-layout-lysbilder.pdf` og `javascript-og-dom.txt` fra `testdokumenter/`.
- [x] Mobilen er satt opp etter README-avsnittet «Mobil på samme nett». Maskinens IP-adresse står i `ALLOWED_HOSTS`, og serveren kjører med `runserver 0.0.0.0:8000`. Prøv adressen på mobilen **i rommet der testen skal være**, før første deltaker.
  - Skolenett som eduroam stenger ofte for trafikk mellom enheter, og da får ikke mobilen kontakt med maskinen. Bruk i så fall et delt nett fra en mobil (hotspot) og koble både PC-en og testmobilen til det. IP-adressen endrer seg da, så legg den nye inn i `ALLOWED_HOSTS` og start serveren på nytt.
  - Windows spør om brannmuren første gang. Tillat på private nett.
- [x] Nettleseren på PC-en er i vanlig vindu, med zoom 100 % og ingen lagrede innlogginger for appen. Logg ut på PC-en og mobilen etter hver deltaker.
- [x] Rollene er fordelt: én **leder** som leser opp og gir oppgavene, og én eller to **observatører** som skriver. Lederen hjelper ikke. Svaret på spørsmål er «Hva ville du gjort hvis du var alene?» *(D1–D3: Christian var både leder og observatør, fordi testene ble kjørt hjemme. Det står i hvert skjema.)*
- [x] Hver deltaker har sagt ja til å være med. Navn skrives ikke ned. Deltakerne kalles D1–D5.

### Hvem

| Deltaker | Studieprogram og år | Har brukt quiz-apper før | Enhet for mobiloppgaven | Dato |
|---|---|---|---|---|
| D1 | Byggingeniør, NTNU Gjøvik. Ikke medstudent, kjenner lederen. Har ikke sett eller brukt appen før. | Ja, Kahoot | Mobil | 8.12.2026 |
| D2 | Tidligere medisinstudent. Ikke medstudent, søster av lederen. Har ikke sett appen før. | Ja, Kahoot | PC | 8.12.2026 |
| D3 | Har studert finans og jobber i finans. Ikke student og ikke medstudent, kjæresten til søsteren til lederen. Tatt med for å få en deltaker som er i jobb. Har ikke sett appen før. | Ja, Kahoot og et quizverktøy på jobben | Mobil (hele testen) | 8.12.2026 |
| D4 | | | | |
| D5 | | | | |

Minst én deltaker gjør oppgave 7 på mobil (SM-6).

## 2. Gjennomføring

### Introduksjon (lederen leser opp)

> Takk for at du vil være med. Vi tester appen, ikke deg, så det finnes ingen gale svar. Tenk gjerne høyt: si hva du ser etter, hva du tror skjer og hva som overrasker deg. Vi hjelper deg ikke underveis, fordi vi vil se hvor appen ikke forklarer seg selv. Hvis du står fast, kan du si «jeg gir opp», så går vi videre. Det tar cirka 30 minutter.

### Oppgavene

Oppgavene beskriver hva deltakeren vil oppnå, ikke hvilke knapper de skal trykke. Lederen gir én oppgave om gangen og leser den ordrett.

| # | Oppgave (leses opp) | Reise | Observatøren ser etter |
|---|---|---|---|
| 1 | «Du har hørt om en app som lager quizer fra forelesningsnotater. Lag deg en bruker med e-posten og passordet på lappen.» | UJ-1 | Finner registreringen, forstår feilmeldinger, leser eller hopper over vilkårssiden (S1b) etter registreringen |
| 2 | «Du tar faget Webutvikling. Gjør klar et sted i appen for det faget.» | UJ-1 | Finner «Nytt emne», forstår ordet «emne» |
| 3 | «Legg inn forelesningsnotatet om HTML. Det ligger på skrivebordet.» | UJ-1 | Finner opplastingen, forstår vilkårene før første opplasting, ser fremdriften |
| 4 | «Lag en quiz på middels nivå med 10 spørsmål.» | UJ-1 | Valg av nivå og antall, forstår stegene mens quizen lages (cirka 10 sekunder i testmodus), og at quizen starter av seg selv på spørsmål 1 |
| 5 | «Ta quizen og lever. Fortell hvor mange du fikk riktig, og hvilke du svarte feil på.» | UJ-1 | Navigering mellom spørsmål, «Se over og lever», forstår resultatet uten fasit, ser KI-merket |
| 6 | «Du skal teste deg på samme notat en gang til. Svar på omtrent halvparten av spørsmålene og lukk fanen, som om du må gå.» | UJ-3 | Finner «Ta på nytt», tør å lukke fanen |
| 7 | «Senere åpner du appen på mobilen. Fortsett der du slapp, og lever.» (Minst én deltaker gjør dette på mobil, de andre på PC-en.) | UJ-3 | Logger inn på mobilen, finner «Fortsett der du slapp» eller «Påbegynt», ser at svarene er lagret, kan lese og trykke på liten skjerm |
| 8 | «Øv på spørsmålene du har svart feil på. Finn ut hva som skjer når du svarer riktig.» | UJ-2 | Finner «Øv på feil» (på resultatet, notatet eller emnet), forstår regelen om to riktige på rad («1 av 2 riktige på rad») og at fasiten vises når et spørsmål er lært |
| 9 | «Legg inn ett notat til, om CSS eller JavaScript, og lag en quiz på et annet nivå.» | UJ-2 | Gjenbruker det de lærte i oppgave 3–4 |
| 10 | «Hvor mye av faget har du øvd på nå? Og når tok du quizene?» | UJ-2 | Finner dekningsgraden for notat og emne og historikken på notatet. Forstår de hva prosenten betyr? Den teller bare nivåene de har tatt quiz på, og emnet er snittet av notatene. |
| 11 | (Valgfri) «Du synes et av spørsmålene var uklart. Si fra om det.» | UJ-2 | Finner «Meld som feil eller uklart» og forstår at det ikke kan angres |
| 12 | (Valgfri) «Notatet har fått filnavnet som navn. Gi det et navn du kjenner igjen.» | UJ-2 | Finner «Endre notatnavn» på notatsiden |

Merknader til oppgavene:

- I testmodus kommer spørsmålene fra mock-svar, og «Ta på nytt» gir de samme spørsmålene. Si det til deltakeren hvis de lurer.
- En fil som ikke er et testdokument, gir en quiz fra standarddokumentet og en merknad om det. Gi bare testdokumentene til deltakerne.
- Timeout og «Prøv igjen» (feiltilfellet i UJ-3) kan ikke testes med mock-svar. Det står ikke på oppgavelisten.
- Ett spørsmål blir lært først etter to riktige svar på rad etter at det kom i feilbanken. I oppgave 8 holder det at deltakeren forstår regelen. Det trenger ikke å skje.
- Resultatsiden viser ikke riktig svar for spørsmål som er besvart feil, før de er lært. Det er med vilje. Noter om deltakeren lurer på det, men forklar det ikke underveis.
- Et spørsmål er dekket når det har minst ett riktig svar og ikke ligger åpent i feilbanken. Dekningsgraden kan derfor være 0 % selv om poengsummen var 5 av 10, hvis alle spørsmålene er besvart feil minst én gang. Det skjedde i prøvekjøringen. Noter hvordan deltakeren tolker tallet i oppgave 10, men forklar det ikke.
- Stopper serveren, starter observatøren den igjen. Svarene er lagret, så deltakeren fortsetter der de var. Noter det i skjemaet.

### Spørsmål etterpå (lederen spør)

1. Hva var lettest, og hva var vanskeligst?
2. Var det noe du ikke skjønte, eller ord du ikke forstod?
3. Hva tenkte du om merket «Laget av KI» og at spørsmålene kan inneholde feil?
4. Ville du brukt appen før en eksamen? Hvorfor eller hvorfor ikke?
5. Hvis du kunne endre én ting, hva ville det vært?

### Observasjonsskjema (ett per deltaker)

Deltaker: D__ · Dato: ____ · Leder: ____ · Observatør: ____ · Enhet i oppgave 7: PC / mobil (modell og nettleser: ____)

| # | Løst? (ja / med nøling / gav opp) | Tid (ca.) | Hvor stoppet de? | Hva misforstod de? | Hva sa de? (sitat) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |
| 9 | | | | | |
| 10 | | | | | |
| 11 | | | | | |
| 12 | | | | | |

Svar på spørsmålene etterpå:

1.
2.
3.
4.
5.

## Observasjoner

### D1

Deltaker: D1 · Dato: 8.12.2026 · Leder: Christian · Observatør: Christian (samme person: testen kjøres alene hjemme, så lederen skriver notatene selv) · Enhet i oppgave 7: mobil (modell og nettleser: iPhone, Safari)

Oppsett: PC-en på hjemmenettet, `runserver 0.0.0.0:8000`, testmodus, `main` på `90d8411`.

| # | Løst? (ja / med nøling / gav opp) | Tid (ca.) | Hvor stoppet de? | Hva misforstod de? | Hva sa de? (sitat) |
|---|---|---|---|---|---|
| 1 | ja | | – | – | |
| 2 | ja | | – | – | |
| 3 | ja | | – | – | |
| 4 | med nøling | | Notatsiden etter opplastingen, der nivå og antall måtte velges på nytt | Trodde nivået og antallet på opplastingssiden gjaldt notatet. De gjelder bare ZIP-filer (F1) | |
| 5 | ja | | «Vis riktige svar» under resultatet | Trodde knappen viste svarene som var riktige, men den viste fasiten for de feil svarene (F2) | |
| 6 | ja | | – | – | |
| 7 | ja | | Ingen steder. Fortsatte forsøket på mobil og leverte uten problemer | Ingenting | |
| 8 | med nøling | | «Øv på feil» etter første øving: 1 av 3 riktige, men de samme tre spørsmålene kom igjen | Forventet at spørsmålet D1 svarte riktig på, var ute av feilbanken. Forstod ikke regelen om to riktige på rad (F3) | |
| 9 | ja | | – | – | |
| 10 | ja | | – | – | |
| 11 | ja | | – | – | |
| 12 | ja | | – | – | |

Svar på spørsmålene etterpå:

1. Lettest var innloggingen. Appen var oversiktlig helt til hun hadde lastet opp og kom til det som ble funnene F1–F3. Det var det vanskeligste.
2. Nei, alt var forståelig.
3. Merket «Laget av KI» var som forventet. At spørsmålene kan inneholde feil, gjorde henne litt usikker på om hun lærer det riktige. Etter noen runder var hun overbevist.
4. Ja. Hun ville kanskje brukt sammendraget vel så mye som quizene.
5. Det hun ville endret, er de tre funnene hun fant (F1–F3).

### D2

Deltaker: D2 · Dato: 8.12.2026 · Leder: Christian · Observatør: Christian (samme person: testen kjøres alene hjemme, så lederen skriver notatene selv) · Enhet i oppgave 7: PC

Oppsett: PC-en hjemme, `runserver 0.0.0.0:8000`, testmodus, `main` på `c61f319` (F1–F3 er rettet).

| # | Løst? (ja / med nøling / gav opp) | Tid (ca.) | Hvor stoppet de? | Hva misforstod de? | Hva sa de? (sitat) |
|---|---|---|---|---|---|
| 1 | med nøling | | Innloggingssiden. Prøvde å logge inn før hun hadde registrert seg | Så ikke at hun måtte lage en bruker først. «Registrer deg» er en liten lenke under «Logg inn» (F4) | |
| 2 | ja | | – | – | |
| 3 | ja | | – | – | |
| 4 | ja | | – | – | |
| 5 | ja | | – | – | |
| 6 | ja | | – | – | |
| 7 | ja | | Ingen steder. Fortsatte forsøket på PC-en og leverte | Ingenting | |
| 8 | ja | | – | – | |
| 9 | ja | | – | – | |
| 10 | ja | | – | – | |
| 11 | ja | | – | – | |
| 12 | ja | | – | – | |

Svar på spørsmålene etterpå:

1. Det var lett og brukervennlig å starte en quiz. Det vanskeligste var at hun ikke tenkte på å registrere seg før hun prøvde å logge inn.
2. «Registrere bruker»: det kunne vært tydeligere at man må registrere seg første gang man bruker appen.
3. Hun syntes det var naturlig at spørsmålene kan inneholde feil når de er laget av KI.
4. Ja, absolutt. Både sammendragene og å teste seg selv er alltid smart, mener hun, og brukervennligheten var grei.
5. Det samme som i svar 1 og 2: å gjøre registreringen tydeligere for nye brukere.

### D3

Deltaker: D3 · Dato: 8.12.2026 · Leder: Christian · Observatør: Christian (samme person: testen kjøres alene hjemme, så lederen skriver notatene selv) · Enhet i oppgave 7: mobil (modell og nettleser: iPhone, Safari)

Oppsett: PC-en på hjemmenettet, `runserver 0.0.0.0:8000`, testmodus, `main` på `ee09c93` (F1–F4 er rettet). D3 gjorde hele testen på telefonen, ikke bare oppgave 7.

| # | Løst? (ja / med nøling / gav opp) | Tid (ca.) | Hvor stoppet de? | Hva misforstod de? | Hva sa de? (sitat) |
|---|---|---|---|---|---|
| 1 | ja | | – | – | |
| 2 | ja | | – | – | |
| 3 | ja | | – | – | Lastet opp en ZIP-fil fra telefonen, og det virket |
| 4 | ja | | – | – | |
| 5 | ja | | – | – | |
| 6 | ja | | – | – | |
| 7 | ja | | Ingen steder. Hele testen ble gjort på telefonen | Ingenting | |
| 8 | ja | | – | – | |
| 9 | ja | | – | – | |
| 10 | ja | | – | – | |
| 11 | ja | | – | – | |
| 12 | ja | | – | – | |

Svar på spørsmålene etterpå:

1. Det letteste var at appen fungerte, og ingenting var vanskelig. Med mange quizer i samme notat blir notatsiden uoversiktlig, fordi quizene havner langt nede på siden (F5).
2. Nei, det var ingenting han ikke skjønte.
3. Han tenkte ikke over merket «Laget av KI».
4. Ja, en smart app som han også kunne brukt i jobben. Han påpekte at han like gjerne kunne lastet opp dokumentet rett i en KI-tjeneste.
5. Ingenting han ville endret.

## 3. Funn

Samle funnene etter alle testene. Ett funn per problem. Skriv hvor mange deltakere som møtte det.

Alvorlighet:

- **Kritisk:** deltakeren kom ikke videre eller mistet data. Rettes før levering.
- **Alvorlig:** deltakeren kom videre, men med stor nøling eller feil forståelse. Bør rettes.
- **Mindre:** kort nøling eller en kommentar. Rettes hvis det er enkelt.
- **Kosmetisk:** ordvalg, utseende. Føres som åpent punkt hvis det ikke rettes.

| # | Skjermbilde og oppgave | Funn | Deltakere (av N) | Alvorlighet | Rettet (commit) eller åpent punkt med begrunnelse |
|---|---|---|---|---|---|
| F1 | S6 opplasting, oppgave 3–4 | Feltene for nivå og antall vises for alle filer, men brukes bare for en ZIP-fil. Ved én vanlig fil må nivå og antall velges en gang til på notatsiden. Overskriften «Quizer for en ZIP-fil» blir oversett. | 1 (D1) | Alvorlig | Rettet i `f4f8a7a`: feltene vises bare når en ZIP-fil er valgt. |
| F2 | S11 resultat, oppgave 5 | «Vis riktige svar (N)» blir lest som «vis svarene jeg hadde riktig», men den viser fasiten for de feil svarene. | 1 (D1) | Mindre | Rettet i `f4f8a7a` og etterpå: navnet er beholdt, og boksen viser nå spørsmålene som ble besvart riktig, med begrunnelse. Fasiten for feil svar står i en egen boks, «Se fasit for feil svar (N)», under den (FR-35 og AD-20 endret). |
| F3 | S12 øvingsresultat, oppgave 8 | Et spørsmål blir lært først etter to riktige på rad (FR-23). Etter ett riktig svar kommer spørsmålet igjen, og D1 trodde det var en feil. Telleren «1 av 2 riktige på rad» forklarte det ikke godt nok. | 1 (D1) | Alvorlig | Rettet i `f4f8a7a`: regelen er beholdt, og poengkortet sier «Et spørsmål forsvinner fra feilbanken først når du har svart riktig på det to ganger på rad.» så lenge noe ligger i feilbanken. |
| F4 | S1 logg inn, oppgave 1 | En ny bruker prøver å logge inn før hen har registrert seg. «Registrer deg» er en liten lenke under «Logg inn»-knappen, og i testmodus står testbrukeren øverst i kortet, så det ser ut som man kan logge inn med en gang. | 1 (D2) | Mindre | Rettet i `1ac33ed`: øverst i innloggingskortet står «Første gang her? Du må lage en bruker før du kan logge inn.» med knappen «Registrer deg». Lenken under skjemaet er beholdt. |
| F5 | S7 notatside, oppgave 4 og 9 | Med mange quizer i samme notat blir notatsiden lang. Quizlista står under dekningsgraden, «Øv på feil» og sammendraget, og «Lag ny quiz» og historikken kommer etter alle quizene. På mobil må man rulle langt. | 1 (D3) | Mindre | Rettet i `7ba8f20`: bare de tre nyeste quizene vises, og de eldre står bak en lukket «Vis eldre quizer (N)». «Lag ny quiz» og historikken kommer da rett etter. |

Åpne punkter føres også i `.logs/<bruker>/issues.md` med lenke til dette dokumentet.

## 4. Oppsummering (SM-6)

| | |
|---|---|
| Antall deltakere | 3 (D1, D2, D3). D1 og D2 er ikke medstudenter, og D3 er ikke student, men i jobb. Det står i Hvem-tabellen. *(3–5)* |
| Datoer | 8.12.2026 (D1, D2 og D3) |
| Påbegynt forsøk videreført på mobil | D1 og D3, begge iPhone med Safari. Gikk uten problemer. D3 gjorde hele testen på telefonen, også opplasting av en ZIP-fil. |
| Antall funn per alvorlighet | 0 kritiske / 2 alvorlige (F1, F3) / 3 mindre (F2, F4, F5) / 0 kosmetiske |
| Rettet | 5: F1, F2 og F3 i `f4f8a7a` (F2 endret igjen i `2978381`), F4 i `1ac33ed`, F5 i `7ba8f20` |
| Åpne punkter | 0 |
| Konklusjon | Ja, kjerneflyten er forståelig uten hjelp. Alle tre deltakerne løste alle tolv oppgavene, ingen gav opp, og bare D1 (oppgave 4 og 8) og D2 (oppgave 1) nølte. Påbegynt forsøk ble videreført på mobil av to deltakere uten problemer, så SM-6 er oppfylt. Det viktigste å rette var de to alvorlige funnene, som begge lå i kjerneflyten: nivå og antall på opplastingssiden (F1) og regelen om to riktige på rad (F3). De ble rettet før D2 og D3 testet, og ingen av dem stoppet der. F4 og F5 er rettet etter testen, men ikke prøvd av en ny deltaker. Forbehold: deltakerne er hentet fra lederens omgangskrets og er ikke medstudenter, lederen var også observatør, og testen gikk i testmodus med mock-svar, så kvaliteten på spørsmålene fra KI er ikke testet. D3 sa at han like gjerne kunne lastet opp dokumentet rett i en KI-tjeneste. Det gjelder hva appen tilfører, ikke om den er forståelig, og er derfor ikke ført som funn. |
