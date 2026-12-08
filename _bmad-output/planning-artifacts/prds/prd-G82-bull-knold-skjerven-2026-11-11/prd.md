---
title: "PRD: Foredragsnotater → Quiz"
status: final
created: 2026-11-11
updated: 2026-12-08
---

# PRD: Foredragsnotater → Quiz

## 0. Om dokumentet

PRD-en beskriver hva gruppe G82 skal bygge i v1 av semesteroppgaven i IBE160, og hvordan vi vet at det virker. Den bygger på [product brief v2](../../briefs/brief-G82-bull-knold-skjerven-2026-09-16/brief.md) og faglærers [tilbakemelding](../../briefs/brief-G82-bull-knold-skjerven-2026-09-16/tilbakemelding-product-brief.md), og på beslutningene gruppa tok i møtet 11. november 2026. Den leses av sensor og faglærer, og den er grunnlaget for arkitektur, epics og stories.

Ordene i ordlisten (kap. 3) brukes med nøyaktig samme betydning i hele dokumentet. Kravene (FR) er nummerert fortløpende og gruppert per funksjon. Antakelsene gruppa har bekreftet, er samlet i kap. 10. Teknologivalg står i [addendum.md](addendum.md), ikke i kravene.

## 1. Visjon

Studenten laster opp forelesningsnotatene sine under egne emner og får en quiz laget av KI, og et sammendrag med de viktigste begrepene (FR-36). Quizen tas i appen og gir poeng. Spørsmål studenten svarer feil på, havner i en feilbank og kommer tilbake til de er lært. En vektet dekningsgrad viser hvor godt studenten kan stoffet i hvert notat og hvert emne.

Å lese notatene på nytt gir gjenkjenning, ikke forståelse. Aktiv gjenkalling virker bedre, men gode quizspørsmål tar tid å lage selv. Studenten vet heller ikke hva hen faktisk ikke kan. Appen tar seg av begge deler: den lager spørsmålene, og den følger opp feilene.

Appen er ikke teknisk unik. Verdien ligger i en stram læringssløyfe: notat → quiz → feilbank → lært. Målet for semesteret er en solid, testet og dokumentert app som sensor kan kjøre lokalt selv.

## 2. Målgruppe

### 2.1 Jobber studenten vil få gjort

- Finne ut hva hen faktisk kan fra en forelesning, ikke bare hva hen kjenner igjen.
- Øve på stoffet uten å bruke tid på å lage spørsmål selv.
- Se progresjon per notat og per emne, så hen vet hva som gjenstår før eksamen.
- Øve på de samme feilene til de sitter.
- Øve på mobilen i små pauser og fortsette der hen slapp.

### 2.2 Ikke målgruppe i v1

- Forelesere som vil lage quizer til studentene sine. Appen har ingen deling eller roller.
- Studenter som vil konkurrere med andre. Appen har ingen sammenligning mellom brukere.

### 2.3 Brukerreiser

Appen er laget for studenter generelt, men designes og testes med medstudenter. Grensesnittet er på norsk, og quizen lages på notatets språk.

**UJ-1. Tore tester seg selv på en forelesning for første gang.**
Tore går 2. år på bachelor og har hørt at det er lurt å teste seg selv før eksamen. Han registrerer seg med e-post og passord og oppretter emnet «Webutvikling». Han laster opp PDF-en fra forelesningen om HTML. Første gang han laster opp, godtar han vilkårene. Han velger middels vanskelighetsgrad og 10 spørsmål og trykker «Lag quiz». Han ser hvilket steg genereringen er på, og knappen er låst så lenge den pågår. Han svarer på alle spørsmålene, leverer og får 7 av 10. Han ser hvilke spørsmål som var feil, men ikke hva som var riktig svar. De tre feilsvarene ligger nå i feilbanken. *(Realiserer FR-1, FR-4, FR-7, FR-8, FR-11 til FR-14, FR-17, FR-19, FR-21.)*

**UJ-2. Tore lager quizer for resten av forelesningene og følger progresjonen.**
Tore likte det og laster opp notatene fra forelesningene om CSS, JavaScript og UX-design under samme emne, samlet i én ZIP-fil som gir en quiz for hvert notat. Før han lager quizer, leser han sammendraget og begrepslisten for hvert notat på notatsiden. For hvert notat lager han quizer på flere vanskelighetsgrader. På emnesiden ser han dekningsgraden for hvert notat og for hele emnet. Han ser også historikken med alle forsøk, dato og poengsum. Kvelden før eksamen åpner han «Øv på feil» på mobilen og jobber seg gjennom feilbanken. Når han har svart riktig på et spørsmål to ganger på rad, er det lært, og nå får han se fasiten. *(Realiserer FR-16, FR-22 til FR-26, FR-32, FR-33 og FR-36.)*

**UJ-3. Tore blir avbrutt midt i en quiz.**
Tore har svart på halvparten av spørsmålene da han må gå. Han lukker fanen. Senere åpner han appen på mobilen og ser at quizen står som påbegynt. Han fortsetter fra spørsmålet han kom til, med de første svarene lagret, og leverer. *(Realiserer FR-18.)*

**Feiltilfelle:** Hvis genereringen får timeout, ser Tore «Prøv igjen». Filen er allerede lagret, så han slipper å laste den opp på nytt. *(FR-15.)*

**UJ-4. Tore laster opp en fil appen ikke kan lese.**
Tore prøver å laste opp et opptak av forelesningen som MP4. Appen avviser filen med en melding om at bare PDF, DOCX, TXT, PPTX, JPG og PNG på maks 50 MB støttes. *(Realiserer FR-8.)*

**UJ-5. Sensor kjører appen uten API-nøkkel.**
Sensor kloner repoet og følger README-en. Testmodus er på som standard. Sensor logger inn som testbrukeren, der det allerede finnes et emne med notater, quizer og historikk. Sensor laster opp et av testdokumentene og får en quiz fra mock-svarene. Sensor tar quizen, øver på feil og ser at dekningsgraden endrer seg. Hele flyten fungerer uten nøkkel. Vil sensor teste med ekte modell, legger hen inn sin egen Anthropic-nøkkel i `.env` og slår av testmodus. *(Realiserer FR-27 til FR-30.)*

## 3. Ordliste

- **Bruker:** En person med konto (e-post og passord). Ser bare sine egne data. I visjonen og brukerreisene kalles brukeren *studenten*.
- **Emne:** En samling notater som brukeren har opprettet og navngitt, for eksempel «Webutvikling». En bruker har mange emner.
- **Notat:** En opplastet fil og alt som hører til den. Har et navn som kan endres (FR-32). Hører til ett emne. Har mange quizer og én feilbank.
- **Fil:** Originalfilen til et notat (PDF, DOCX, TXT, PPTX, JPG eller PNG, maks 50 MB). Lagres slik at nye quizer kan lages uten ny opplasting.
- **Vilkår:** Teksten brukeren må godta før første opplasting.
- **Generering:** Kallet til KI-modellen som lager en quiz eller et sammendrag fra filen.
- **Sammendrag:** En kort oppsummering av notatet i noen avsnitt, med en begrepsliste: de viktigste begrepene i notatet med en kort forklaring. Laget av KI, på notatets språk. Ett per notat (FR-36).
- **Quiz:** Et sett spørsmål laget fra ett notat med én vanskelighetsgrad og et valgt antall spørsmål (5–30). Et notat kan ha mange quizer.
- **Vanskelighetsgrad:** Lett, middels eller vanskelig. Gjelder hele quizen og alle spørsmålene i den.
- **Spørsmål:** Hører til én quiz. Har tre ulike alternativer, og nøyaktig ett av dem er riktig.
- **Fasit:** Det riktige alternativet for et spørsmål.
- **Forsøk:** Én gjennomføring av en quiz. Er enten *påbegynt* (svar lagres, ikke levert) eller *levert* (har poengsum). En quiz kan ha mange forsøk.
- **Poengsum:** Antall riktige svar av antall spørsmål i et levert forsøk.
- **Feilbank:** Spørsmålene i et notat som brukeren har svart feil på og ennå ikke har lært. Én feilbank per notat. «Øv på feil» for et emne bruker feilbankene til alle notatene i emnet.
- **Øv på feil:** En økt med spørsmålene i feilbanken til et notat eller et emne, med alternativene i ny rekkefølge og uten fasit.
- **Lært:** Et spørsmål er lært når det er besvart riktig to ganger på rad etter at det kom i feilbanken. Det tas da ut av feilbanken.
- **Meldt spørsmål:** Et spørsmål brukeren har meldt som feil eller uklart (FR-31). Det er ute av feilbanken, dekningsgraden og nye økter.
- **Dekket:** Et spørsmål er dekket når det er besvart riktig og ikke ligger i feilbanken.
- **Dekningsgrad:** Andelen dekkede spørsmål, vektet etter vanskelighetsgrad (se FR-24). Finnes for notat og emne.
- **Historikk:** Liste over alle leverte forsøk for et notat, med dato og poengsum.
- **Testmodus:** Driftsmodus der genereringen bruker mock-svar i stedet for å kalle KI-modellen. Sammendraget lages da lokalt av appen fra teksten i notatet (FR-36).
- **Mock-svar:** Lagrede svar fra ekte genereringer på testdokumentene.
- **Testdokument:** En av de faste filene som brukes til testing og i testmodus. Settet består minst av en vanlig tekst-PDF på ca. 10 sider, en lysbilde-PDF, en skannet PDF, en DOCX og en TXT.
- **Testbruker:** En ferdig konto med eksempeldata som sensor kan logge inn med i testmodus.

## 4. Funksjoner og krav

### 4.1 Konto og innlogging

**Beskrivelse:** Brukeren registrerer seg med e-post og passord og logger inn. Alle data er knyttet til brukeren, og ingen kan se eller endre en annen brukers data. Brukeren kan endre passordet sitt (FR-37) og slette kontoen sin (FR-38). V1 har ikke glemt passord. *(Endret 6.12.2026, tilbakemelding fra Magnus.)*

#### FR-1: Registrere konto
En besøkende kan registrere seg med e-post og passord. Realiserer UJ-1.
- En e-post som allerede er registrert, gir en feilmelding, og det lages ingen ny konto.
- En ugyldig e-postadresse gir en feilmelding.
- Passordet må ha minst 8 tegn.

#### FR-2: Logge inn og ut
En bruker kan logge inn med e-post og passord og logge ut.
- Feil passord eller ukjent e-post avvises med samme melding, slik at det ikke avsløres om e-posten finnes.
- Etter utlogging gir sider som krever innlogging, en omdirigering til innloggingssiden.

#### FR-3: Bare egne data
En bruker kan bare se og endre sine egne emner, notater, quizer, forsøk og feilbanker.
- Endrer en bruker en ID i URL-en til en annen brukers data, får hen «ikke funnet», ikke dataene.
- Dette gjelder alle sider og alle handlinger som endrer data.

#### FR-37: Endre passord
En innlogget bruker kan endre passordet sitt på kontosiden. *(Lagt til 6.12.2026, tilbakemelding fra Magnus. Var videre arbeid.)*
- Brukeren skriver det nåværende passordet og det nye passordet to ganger.
- Feil nåværende passord, to ulike nye passord, et nytt passord som er likt det nåværende, eller et nytt passord som bryter passordreglene (de samme som ved registrering, i dag minst 8 tegn, FR-1) gir en feilmelding. Feilene står samlet øverst i skjemaet og er koblet til feltet de gjelder. Passordet endres ikke.
- Brukeren blir innlogget etter endringen og får beskjed om at passordet er endret. Andre innlogginger med det gamle passordet logges ut.
- Testbrukeren (FR-28) kan ikke endre passordet, fordi alle som tester appen, deler den. Kontosiden sier det i stedet for å vise skjemaet.
- Prioritet: bør.

#### FR-38: Slette konto
En innlogget bruker kan slette kontoen sin etter å ha bekreftet det med passordet sitt. *(Lagt til 6.12.2026, tilbakemelding fra Magnus. Var videre arbeid.)*
- Kontoen slettes med alle emnene, notatene med filene, quizene, forsøkene, historikken, feilbanken, sammendragene og ZIP-opplastingene.
- Bekreftelsessiden sier hva som slettes. Feil passord gir en feilmelding, og ingenting slettes.
- Etter slettingen er brukeren logget ut og kommer til innloggingssiden, som sier at kontoen er slettet.
- Andre brukeres data påvirkes ikke.
- Kontoen kan slettes også før vilkårene er godtatt (FR-7).
- Testbrukeren (FR-28) kan ikke slettes.
- Prioritet: bør.

### 4.2 Emner

**Beskrivelse:** Brukeren organiserer notatene sine i emner hen lager selv.

#### FR-4: Opprette emne
En bruker kan opprette et emne med et navn. Realiserer UJ-1.
- Navnet kan ikke være tomt.
- To emner hos samme bruker kan ikke ha samme navn.

#### FR-5: Gi emne nytt navn
En bruker kan gi et emne nytt navn.
- Notater, quizer og historikk i emnet påvirkes ikke.

#### FR-6: Slette emne
En bruker kan slette et emne etter å ha bekreftet det.
- Alle notater i emnet slettes, med filene, quizene, forsøkene, feilbankene og historikken deres.
- Andre emner og dekningsgraden deres påvirkes ikke.
- Et notat kan også slettes alene (FR-10), og det kan en quiz også (FR-34). *(Endret 3.12.2026 og 6.12.2026, tilbakemelding fra Magnus.)*

#### FR-32: Gi notat nytt navn
En bruker kan gi et notat nytt navn. Realiserer UJ-2.
- Når notatet lastes opp, får det navnet på filen uten filendelse.
- Navnet kan ikke være tomt, men det trenger ikke være unikt.
- Det opprinnelige filnavnet beholdes.
- Quizer, feilbank og historikk påvirkes ikke.
- Prioritet: bør. *(Lagt til 30.11.2026, gruppemøtet 29.11, D5.)*

### 4.3 Opplasting og vilkår

**Beskrivelse:** Brukeren laster opp en fil under et emne, og filen blir et notat. Før første opplasting må brukeren godta vilkårene. Siden minner om at innholdet sendes til en ekstern KI-tjeneste.

#### FR-7: Godta vilkår én gang
En bruker må godta vilkårene før første opplasting. Realiserer UJ-1.
- Vilkårene vises bare ved første opplasting. Har brukeren godtatt dem, vises de ikke igjen.
- Uten godkjenning kan brukeren ikke laste opp.
- Vilkårene sier at brukeren er ansvarlig for personopplysninger i notatene, og at innholdet sendes til en ekstern KI-tjeneste (Anthropic).
- Vilkårene sier at quizene lages av KI og kan inneholde feil (NFR-9).
- Tidspunktet for godkjenningen lagres på brukeren.

#### FR-8: Laste opp fil
En bruker kan laste opp en fil i formatet PDF, DOCX, TXT, PPTX, JPG eller PNG, på maks 50 MB og uansett sideantall, under et emne. Realiserer UJ-1 og UJ-4. *(PPTX og bilder lagt til 6.12.2026, tilbakemelding fra Magnus. Var videre arbeid.)*
- En fil over 50 MB avvises med en melding som oppgir grensen. *(Endret fra 5 MB 6.12.2026, tilbakemelding fra Magnus, sammen med FR-33.)*
- En fil i et annet format, for eksempel MP4, gammel PowerPoint (PPT) eller GIF, avvises med en melding som oppgir formatene som støttes.
- Innholdet sjekkes, ikke bare endelsen. Et bilde som ikke kan leses, eller en fil som bare har fått endelsen .pptx, avvises på samme måte.
- Filen lagres, slik at nye quizer kan lages uten ny opplasting.
- Opplastingssiden viser en kort melding om at innholdet sendes til en ekstern KI-tjeneste.

#### FR-9: Lese innholdet i filen
Appen sender innholdet i filen til KI-modellen.
- En PDF sendes hel, slik at lysbilder og skannede sider kan brukes.
- En PDF over 20 MB er for stor til å sendes hel. Fra den hentes teksten ut og sendes, som for DOCX og TXT. Skannede sider og bilder går da tapt, og en PDF uten tekst gir feilen «for lite innhold». Grensen gir margin under API-grensen på 32 MB per forespørsel, fordi filen blir en tredjedel større når den sendes. *(Lagt til 6.12.2026 sammen med FR-33.)*
- Fra DOCX og TXT hentes teksten ut og sendes. Fra en DOCX kommer også tabellene med, én linje per rad, men ikke topptekst og bunntekst. *(Tabellene lagt til 8.12.2026.)*
- Fra PPTX hentes teksten ut og sendes, lysbilde for lysbilde: tittel, tekstbokser, tabeller og notatene til foredragsholderen. Bare tekstbokser, tabeller og notater brukes, ikke bilder, diagrammer eller SmartArt, og det står på opplastingssiden. En PPTX uten tekst gir feilen «for lite innhold». *(Lagt til 6.12.2026.)*
- Et bilde (JPG eller PNG) sendes som bilde, så modellen kan lese håndskrift, tavlebilder og skjermbilder av lysbilder. Bildet skaleres ned til høyst 1568 piksler på den lengste siden før det sendes. Er det likevel for stort for KI-tjenesten, får brukeren «Bildet er for stort eller detaljert. Prøv et mindre bilde.» Et bilde fra iPhone må være JPEG, ikke HEIC. *(Lagt til 6.12.2026.)*
- Alle de fem testdokumentene gir en quiz, også lysbilde-PDF-en og den skannede PDF-en.

#### FR-10: Slette notat
En bruker kan slette et notat etter å ha bekreftet det.
- Notatet slettes med filen, quizene, forsøkene, feilbanken og historikken.
- Etter slettingen kommer brukeren til emnesiden.
- Spørsmålene fra notatet fjernes fra «Øv på feil» for hele emnet. Poengsummen for en levert øving regnes på nytt fra spørsmålene som er igjen. En øving som bare hadde spørsmål fra notatet, slettes.
- Andre notater og dekningsgraden deres påvirkes ikke. Dekningsgraden for emnet regnes etterpå bare av de andre notatene (FR-25).
- En enkelt quiz kan slettes uten notatet (FR-34). *(Endret 6.12.2026.)*
- *(Fjernet 11.11.2026, lagt inn igjen med samme ID 3.12.2026 etter tilbakemelding fra Magnus: et notat som er lastet opp feil eller ikke trengs, ble stående.)*

#### FR-33: Laste opp flere notater som ZIP
En bruker kan laste opp en ZIP-fil med flere notater under et emne, og få én quiz per notat. Realiserer UJ-2. *(Lagt til 6.12.2026, tilbakemelding fra Magnus: med mange forelesningsnotater tok det for lang tid å laste opp og lage quiz for hvert av dem.)*
- På opplastingssiden velger brukeren ZIP-filen sammen med vanskelighetsgrad og antall spørsmål (FR-11), én gang for hele ZIP-en.
- Hver gyldig fil i ZIP-en blir ett notat i emnet, nøyaktig som om den var lastet opp alene (FR-8). Mapper i ZIP-en flates ut, og bare filnavnet brukes.
- Appen lager én quiz per notat, én etter én, på en fremdriftsside som viser status for hvert notat. En quiz som feiler, kan prøves på nytt (FR-15), og de andre lages videre. Når alle quizene er laget og ingen filer er hoppet over, kommer brukeren til emnesiden. Er filer hoppet over, blir fremdriftssiden stående med listen over dem og en lenke til emnet.
- Ugyldige filer hoppes over og vises med grunnen: feil format, over 50 MB, tom fil eller fil som ikke kan leses. En ZIP inne i ZIP-en hoppes over.
- ZIP-filen kan være på maks 500 MB utpakket og ha maks 50 filer (og maks 1000 filer og mapper i alt). En ZIP over grensene, en ZIP som ikke kan åpnes, og en ZIP uten gyldige filer avvises med en melding, og ingenting lagres.
- Vilkårene må være godtatt (FR-7). Genereringen skjer mens brukeren venter, uten bakgrunnsjobb, som i FR-12.
- Prioritet: bør.

### 4.4 Lage quiz

**Beskrivelse:** For et notat velger brukeren vanskelighetsgrad og antall spørsmål, og appen lager en quiz med KI. Genereringen skjer mens brukeren venter, uten bakgrunnsjobb. Brukeren ser hvilket steg genereringen er på.

#### FR-11: Velge vanskelighetsgrad og antall
En bruker kan velge vanskelighetsgrad (lett, middels eller vanskelig) og antall spørsmål (5–30) før genereringen. Realiserer UJ-1.
- Antall utenfor 5–30 kan ikke velges.
- Standardvalg er middels og 10 spørsmål.

#### FR-12: Generere quiz
Appen lager en quiz med det valgte antallet spørsmål på valgt vanskelighetsgrad. Realiserer UJ-1.
- En PDF på 10 sider gir nøyaktig det valgte antallet spørsmål.
- Hvert spørsmål har tre ulike alternativer og nøyaktig ett riktig svar.
- Ingen to spørsmål i samme quiz er like.
- Spørsmålene er på samme språk som notatet.

#### FR-13: Sjekke formatet og generere på nytt én gang
Appen sjekker at svaret fra KI-modellen følger formatet i FR-12.
- Feil format er feil antall spørsmål, et annet antall alternativer enn tre, et annet antall riktige svar enn ett, to like alternativer eller to like spørsmål.
- Ved feil format genereres quizen på nytt én gang. Er formatet fortsatt feil, får brukeren en feilmelding og ingen quiz lagres.

#### FR-14: Vise fremdrift og låse knappen
Brukeren ser hvilket steg genereringen er på, og kan ikke starte en ny generering for samme notat før den er ferdig. Realiserer UJ-1.
- Knappen «Lag quiz» er låst fra den trykkes til genereringen er ferdig eller har feilet.
- Stegene er «Leser filen», «Lager spørsmål» og «Sjekker quizen».

#### FR-15: Timeout og «Prøv igjen»
Tar genereringen for lang tid, avbrytes den, og brukeren får knappen «Prøv igjen». Realiserer UJ-3.
- «Prøv igjen» bruker den lagrede filen og samme valg, uten ny opplasting.
- Grensen er 120 sekunder.

#### FR-16: Flere quizer per notat
En bruker kan lage flere quizer for samme notat, med samme eller ulike valg. Realiserer UJ-2.
- Hver quiz vises for seg på notatsiden med vanskelighetsgrad, antall spørsmål og dato.
- Spørsmål kan gå igjen på tvers av quizer om samme notat.
- En quiz kan slettes alene (FR-34), eller sammen med notatet (FR-10) eller emnet (FR-6). *(Endret 6.12.2026.)*

#### FR-34: Slette en quiz
En bruker kan slette en enkelt quiz etter å ha bekreftet det. *(Lagt til 6.12.2026, tilbakemelding fra Magnus: en quiz med dårlige spørsmål eller feil nivå ble stående. Var videre arbeid.)*
- Quizen slettes med spørsmålene, forsøkene og historikken for quizen, og spørsmålene tas ut av feilbanken.
- Bekreftelsessiden sier hva som slettes. Etter slettingen kommer brukeren til notatsiden, som sier at quizen er slettet.
- Spørsmålene fra quizen fjernes fra «Øv på feil» for notatet og for hele emnet. Poengsummen for en levert øving regnes på nytt fra spørsmålene som er igjen. En øving som bare hadde spørsmål fra quizen, slettes.
- Notatet, filen og de andre quizene påvirkes ikke, heller ikke dekningsgraden for spørsmålene deres. Dekningsgraden for notatet regnes etterpå bare av de andre quizene (FR-24).
- Prioritet: bør.

### 4.5 Ta quiz

**Beskrivelse:** Brukeren tar quizen i appen. Svarene lagres underveis, så et forsøk kan fortsettes senere. Ved levering får brukeren poengsum og ser hvilke svar som var riktige og gale. Bak «Vis riktige svar» står spørsmålene som ble besvart riktig, med begrunnelse, og bak «Se fasit for feil svar» står fasiten for de feil svarene (FR-35).

#### FR-17: Svare og levere
En bruker kan svare på spørsmålene i en quiz og levere. Realiserer UJ-1.
- Brukeren kan ikke levere før alle spørsmålene er besvart. Appen viser hvilke som mangler.
- Brukeren kan endre et svar før levering.

#### FR-18: Fortsette et påbegynt forsøk
Svarene i et forsøk lagres underveis, og brukeren kan fortsette et påbegynt forsøk senere, også fra en annen enhet. Realiserer UJ-3.
- Lukker brukeren fanen etter å ha svart på halvparten, er de svarene der når hen åpner forsøket igjen.
- Påbegynte forsøk vises som «påbegynt» på notatsiden.
- Et påbegynt forsøk påvirker ikke feilbanken, dekningsgraden eller historikken.
- En quiz har høyst ett påbegynt forsøk om gangen. Starter brukeren quizen på nytt, fortsetter hen det påbegynte forsøket.

#### FR-19: Se resultat med fasiten skjult
Etter levering ser brukeren poengsummen og om hvert svar var riktig eller galt. Realiserer UJ-1.
- Fasiten vises ikke for spørsmål som er besvart feil, med mindre brukeren selv åpner «Se fasit for feil svar» (FR-35). *(Endret 6.12.2026 og 8.12.2026, brukertest 6.5.)*
- Forsøket lagres i historikken med dato og poengsum.

#### FR-20: Ta en quiz på nytt
En bruker kan ta en quiz hen har levert, på nytt. Det gir et nytt forsøk.
- Alle leverte forsøk vises i historikken.

#### FR-35: Vise riktige svar og fasit på resultatet
Resultatet av et forsøk eller en øving har to lukkede bokser etter svarlista. Realiserer UJ-1 og UJ-2.
- «Vis riktige svar (N)» viser hvert spørsmål som ble besvart riktig i økten, med svaret og begrunnelsen. N er antall riktige. Uten riktige svar vises ikke boksen.
- «Se fasit for feil svar (N)» viser spørsmålet, brukerens eget svar, riktig svar og begrunnelse for hvert spørsmål som ble besvart feil i økten. Uten feil svar vises ikke boksen.
- Begge boksene er lukket når resultatet åpnes, og fasiten for feil svar står ikke andre steder på siden.
- Å åpne en boks endrer ikke feilbanken, telleren for riktige på rad, poengsummen eller dekningsgraden. Et spørsmål er fortsatt lært først etter to riktige på rad (FR-23).
- Spørsmål som er lært, viser fasiten i resultatlista som før og står ikke i fasitboksen. Et spørsmål som er både lært og meldt, har ingen fasit i lista (FR-31) og står derfor i fasitboksen med merknaden.
- Et meldt spørsmål (FR-31) står i boksen med en merknad om at fasiten eller begrunnelsen kan være feil.
- Fasiten vises aldri mens brukeren tar quizen eller øver (FR-22).
- Prioritet: bør. *(Lagt til 6.12.2026, tilbakemelding fra Magnus. Endret 8.12.2026 etter brukertest 6.5, funn F2: «Vis riktige svar» viste fasiten for feil svar, men navnet ble lest som svarene som var riktige. Den boksen viser nå de riktige svarene, og fasiten for feil svar har fått sin egen boks.)*

### 4.6 Feilbank og «Øv på feil»

**Beskrivelse:** Hvert notat har en feilbank. Spørsmål som besvares feil, havner der og blir værende til de er lært.

#### FR-21: Feilsvar havner i feilbanken
Når et forsøk leveres, legges hvert spørsmål som er besvart feil, i notatets feilbank. Realiserer UJ-1.
- Et spørsmål ligger høyst én gang i feilbanken.
- Svarer brukeren feil på et spørsmål som allerede ligger i feilbanken, nullstilles telleren for riktige svar på rad.

#### FR-22: Øv på feil
En bruker kan starte «Øv på feil» for et notat eller for et emne. For et notat får hen spørsmålene i notatets feilbank. For et emne får hen spørsmålene i feilbankene til alle notatene i emnet. Alternativene står i ny rekkefølge og uten fasit. Realiserer UJ-2.
- Alternativene stokkes på nytt for hver økt.
- Er feilbanken tom (for et emne: alle notatenes feilbanker), er knappen låst og viser at det ikke er noe å øve på.
- Tallet på knappen er antall spørsmål økten får.
- Brukeren kan ha én påbegynt øving per notat og én per emne samtidig.
- Brukeren svarer på alle spørsmålene i økten og leverer. Svarene lagres underveis på samme måte som i et forsøk (FR-18).
- Økten vises ikke i historikken.
- *(Endret 30.11.2026: øving for et emne, gruppemøtet 29.11, D2.)*

#### FR-23: Lært etter to riktige på rad
Et spørsmål er lært når det er besvart riktig to ganger på rad etter at det kom i feilbanken. Det tas da ut av feilbanken, og fasiten vises. Realiserer UJ-2.
- Et nytt feilsvar nullstiller telleren.
- Fasiten vises ikke før spørsmålet er lært, med mindre brukeren selv åpner «Se fasit for feil svar» på resultatet (FR-35).
- Resultatsiden forklarer regelen så lenge noe ligger i feilbanken: «Et spørsmål forsvinner fra feilbanken først når du har svart riktig på det to ganger på rad.» *(Lagt til 8.12.2026, brukertest 6.5, funn F3.)*
- Svar i «Øv på feil», enten den gjelder notatet eller emnet, og i nye forsøk på den opprinnelige quizen teller alle.

#### FR-31: Melde et spørsmål som feil eller uklart
En bruker kan melde et spørsmål som feil eller uklart fra resultatet av et forsøk eller en øvingsøkt. Meldingen lagres med tidspunkt og kan ikke angres. Realiserer UJ-2.
- Et meldt spørsmål er ikke i feilbanken og kommer ikke med i nye forsøk eller øvingsøkter.
- Et meldt spørsmål telles ikke i dekningsgraden, verken som dekket eller i nevneren.
- Fasiten vises fortsatt ikke i resultatlista. Bak «Se fasit for feil svar» eller «Vis riktige svar» står den med en merknad om at den kan være feil (FR-35). *(Endret 6.12.2026 og 8.12.2026.)*
- Står spørsmålet i en påbegynt økt, vises det der som før, men svaret påvirker ikke feilbanken.
- Prioritet: kan kuttes. *(Lagt til 25.11.2026 etter faglærers tilbakemelding, § 4.1.)*

### 4.7 Progresjon

**Beskrivelse:** Brukeren ser hvor godt hen kan stoffet, per notat og per emne. Dekningsgraden belønner at brukeren mestrer de vanskelige spørsmålene.

#### FR-24: Dekningsgrad per notat
Appen viser dekningsgraden for hvert notat. Realiserer UJ-2.
- For hver vanskelighetsgrad regnes andelen dekkede spørsmål av alle spørsmålene på det nivået i notatets quizer.
- Et nivå teller med når brukeren har levert minst én quiz eller øving med svar på nivået. Nivåer som ikke er gjort, trekker ikke ned.
- Dekningsgraden er det vektede snittet av nivåene som teller, med vektene 20 % for lett, 30 % for middels og 50 % for vanskelig, delt på summen av vektene som teller.
- Lett 0 %, middels 20 % og vanskelig ikke gjort gir (0,2 × 0 % + 0,3 × 20 %) / 0,5 = 12 %.
- Lett 100 %, middels 50 % og vanskelig ikke gjort gir (0,2 × 100 % + 0,3 × 50 %) / 0,5 = 70 %.
- Har brukeren bare gjort lett og har alt riktig, er dekningsgraden 100 %.
- Lager brukeren en ny quiz på et nivå som allerede er gjort, kan dekningsgraden gå ned, fordi de nye spørsmålene ikke er besvart ennå. En ny quiz på et nivå som ikke er gjort, endrer ingenting før den er levert.
- Har ingen nivåer blitt gjort, har notatet ingen dekningsgrad.
- Spørsmål som ennå ikke er besvart i et levert forsøk, er ikke dekket.
- Meldte spørsmål telles ikke (FR-31).
- *(Endret 30.11.2026: nivåer som ikke er gjort, trekker ikke ned, gruppemøtet 29.11, D3. Dette erstatter faglærerens forslag om at dekningsgraden ikke kan bli over 50 % uten quiz på vanskelig, § 4.5 i tilbakemeldingen. Faglæreren skrev at det er greit så lenge det er bevisst.)*

#### FR-25: Dekningsgrad per emne
Appen viser dekningsgraden for hvert emne som snittet av notatenes dekningsgrad, uavhengig av hvor lange notatene er. Realiserer UJ-2.
- To notater med 80 % og 40 % gir 60 % for emnet.
- Notater uten dekningsgrad (ingen gjorte nivåer) telles ikke med i snittet.
- Et emne uten notater, eller der ingen notater har en dekningsgrad, viser ingen dekningsgrad.

#### FR-26: Historikk
Appen viser historikken for hvert notat, med alle leverte forsøk, dato, quiz og poengsum. Realiserer UJ-2.
- Det nyeste forsøket står øverst.

### 4.8 Testmodus og kjørbarhet

**Beskrivelse:** Sensor skal kunne kjøre hele kjerneflyten lokalt etter README-en, uten gruppas API-nøkkel, slik faglærer har bedt om. Alle data lagres lokalt i en database på maskinen.

#### FR-27: Testmodus med mock-svar
I testmodus bruker genereringen mock-svar i stedet for å kalle KI-modellen. Realiserer UJ-5.
- Mock-svarene er lagret fra ekte genereringer på testdokumentene.
- Valgt vanskelighetsgrad og antall respekteres. For hvert testdokument og hver vanskelighetsgrad er det lagret 30 spørsmål, og appen bruker de første N.
- Lastes det opp en annen fil enn et testdokument, brukes mock-svarene for et standard testdokument, og appen viser at innholdet er forhåndslagret.
- Testmodus er på når flagget for testmodus i `.env` er på, eller når det ikke finnes noen API-nøkkel.

#### FR-28: Testbruker med eksempeldata
Appen har en testbruker som sensor kan logge inn med i testmodus. Realiserer UJ-5.
- E-post og passord står i README-en.
- Testbrukeren har allerede et emne med notater, quizer, leverte forsøk og en feilbank, slik at dekningsgrad og historikk vises med en gang.

#### FR-29: Konfigurasjon i `.env`
API-nøkkel, modellnavn og testmodus settes i `.env`. Repoet har `.env.example`.
- Standardmodellen er Claude Sonnet 5.5. Den kan byttes til en annen Anthropic-modell ved å endre modellnavnet.
- `.env` med ekte nøkkel ligger ikke i repoet.

#### FR-30: README for lokal kjøring
README-en beskriver hvordan appen installeres og kjøres lokalt, hvordan sensor logger inn som testbrukeren, og hvordan sensor eventuelt legger inn sin egen nøkkel for å teste med ekte modell.
- Med en ny klone og README-en kjører hele kjerneflyten i testmodus uten API-nøkkel.

### 4.9 Sammendrag og begrepsliste

**Beskrivelse:** Hvert notat får et sammendrag og en begrepsliste laget av KI, så studenten raskt ser hva notatet handler om og hvilke begreper som er viktige. *(Lagt til 6.12.2026, tilbakemelding fra Magnus. Var videre arbeid.)*

#### FR-36: Sammendrag og begrepsliste
Appen lager et sammendrag og en begrepsliste for hvert notat når det lastes opp, også for hvert notat fra en ZIP-fil (FR-33). Realiserer UJ-2.
- Sammendraget er opptil 6 korte avsnitt. Begrepslisten har opptil 15 begreper, hvert med en kort forklaring. Begge bygger bare på notatet og er på notatets språk.
- Notatsiden viser dem i kortet «Sammendrag og begreper» over quizene. Kortet er merket «Laget av KI» med modellen og at innholdet kan inneholde feil (NFR-9).
- Sammendraget lages mens brukeren venter, uten bakgrunnsjobb, som i FR-12. Etter vanlig opplasting lages det på notatsiden, og ved ZIP-opplasting på fremdriftssiden, etter at alle quizene er laget. Forlater brukeren siden før det er ferdig, fortsetter det når notatsiden åpnes igjen.
- Feiler det, eller tar det mer enn 120 sekunder, vises feilen og «Prøv igjen» (FR-15). Det stopper aldri quizene.
- Et notat med for lite tekst gir feilen «for lite innhold» (FR-9), uten kall til KI-modellen.
- Et notat som ble lastet opp før funksjonen kom, får knappen «Lag sammendrag».
- I testmodus kalles ikke KI-modellen. Sammendraget lages av appen fra de første setningene i notatet, og det er merket «Testmodus» (FR-27).
- Sammendraget slettes med notatet og emnet (FR-6, FR-10). Det kan ikke redigeres eller slettes alene.
- Prioritet: bør.

## 5. Tverrgående krav og regelverk

### 5.1 Tverrgående krav (NFR)

- **NFR-1 Mobil:** Quiz, «Øv på feil», feilbank og historikk kan brukes på en skjerm som er 360 px bred, uten vannrett rulling.
- **NFR-2 Sikkerhet:** Passord lagres bare som hash. Alle sider unntatt innlogging og registrering krever innlogging. Tilgang sjekkes på eier for hver forespørsel (se FR-3).
- **NFR-3 Personvern:** Filer og data lagres bare lokalt i appens database og filområde. Innhold sendes bare til KI-tjenesten ved generering av quiz og sammendrag, og aldri i testmodus.
- **NFR-4 Lokal kjøring:** Appen krever ingen betalte kontoer, ingen eksterne tjenester utenom KI-modellen og ingen database-server.
- **NFR-5 KI-kall samlet:** Alle kall til KI-modellen går gjennom én modul, slik at modell, prompt og testmodus styres ett sted.
- **NFR-6 Språk:** Grensesnittet er på norsk. Quizen lages på notatets språk.
- **NFR-7 Sporbar KI-kvalitet:** Hver quiz og hvert sammendrag lagrer hvilken modell og prompt-versjon som laget det.

### 5.2 Universell utforming (WCAG 2.2)

**NFR-8:** Alle sider oppfyller WCAG 2.2 på nivå A og AA. Det er den nyeste versjonen av standarden. Konkret betyr det blant annet:
- Hele kjerneflyten kan gjøres med bare tastatur: registrere, logge inn, laste opp, lage quiz, svare, levere og øve på feil.
- Fokus er alltid synlig og skjules ikke av andre elementer (2.4.7, 2.4.11).
- Klikkflater er minst 24 × 24 px (2.5.8). Svaralternativene er radioknapper med etikett, ikke bare farge.
- Tekst har kontrast på minst 4,5:1, og store tekster og grensesnittelementer minst 3:1 (1.4.3, 1.4.11).
- Riktig og galt vises med tekst eller ikon i tillegg til farge (1.4.1).
- Innloggingen godtar innliming og passordbehandlere og krever ingen kognitiv test (3.3.8).
- Feilmeldinger, for eksempel ved avvist fil eller manglende svar, vises som tekst ved feltet og leses opp av skjermleser (3.3.1, 4.1.3).
- Fremdriften under generering og resultatet etter levering meldes til skjermleser som statusmeldinger (4.1.3).
- Sidene har `lang="no"`. Spørsmålene merkes med notatets språk når det ikke er norsk (3.1.1, 3.1.2).
- Siden fungerer med 200 % tekstforstørrelse og ved 320 px bredde uten vannrett rulling (1.4.4, 1.4.10).
- Ingen funksjon krever dra-og-slipp. Opplasting kan alltid gjøres med en vanlig filvelger (2.5.7).

**Slik følger BMAD dette opp:** UX-spesifikasjonen (`bmad-ux`) beskriver hvordan hvert skjermbilde oppfyller NFR-8. Hver story med grensesnitt har akseptansekriterier for universell utforming, og kodegjennomgangen sjekker dem før storyen er ferdig.

### 5.3 EU AI Act

Gruppa vurderer appen som et KI-system med *begrenset risiko* (nivå 3 av 4). Det betyr at den har krav om åpenhet. Appen er ikke et høyrisikosystem for utdanning, fordi den ikke vurderer læringsutbytte med KI. KI lager bare spørsmålene og sammendragene. Retting, poengsum, feilbank og dekningsgrad er faste regler i koden.

**NFR-9 Merking av KI-innhold:** Brukeren får tydelig beskjed om at quizene er laget av KI.
- Hver quiz er merket «Laget av KI» der den vises, på notatsiden, mens den tas og i «Øv på feil».
- Merkingen gjelder også i testmodus, fordi mock-svarene kommer fra ekte genereringer.
- Merkingen sier hvilken modell som laget quizen (NFR-7), og at spørsmålene kan inneholde feil.
- Sammendraget og begrepslisten er merket «Laget av KI» på samme måte. Et sammendrag fra testmodus er merket «Testmodus», fordi det ikke er laget av KI (FR-36).
- Vilkårene opplyser om det samme (FR-7).

## 6. Ikke-mål

- Appen er ikke en chatbot og svarer ikke på spørsmål om stoffet.
- Appen lager ikke noe annet enn quizer, sammendrag og begrepslister (FR-36).
- Appen hostes ikke offentlig i v1. Den kjøres lokalt.
- Appen deler ikke data mellom brukere og har ingen roller.
- Ingenting kan lastes ned fra appen.

## 7. Omfang

### 7.1 Med i v1

Alt i kap. 4: konto (med endring av passord og sletting av konto fra 6.12.2026), emner, opplasting med vilkår, quizgenerering med formatsjekk, quiz med lagring underveis, feilbank og «Øv på feil», dekningsgrad og historikk, sammendrag og begrepsliste (fra 6.12.2026), testmodus og README. I tillegg kommer kravene i kap. 5, blant annet universell utforming etter WCAG 2.2 og merking av KI-innhold etter AI Act.

### 7.2 Ikke med i v1 (videre arbeid)

- **Valg av detaljnivå for sammendraget:** Sammendrag og begrepsliste er med i v1 fra 6.12.2026 (FR-36), men studenten kan ikke velge hvor detaljert det er.
- **Temaer innen et emne:** Notater og quizer kan grupperes i temaer. For eksempel kan HTML, CSS og JavaScript i emnet webutvikling samles i temaet «programmeringsspråk».
- **Videre læring:**
  - KI-genererte oppfølgingsquizer om temaene studenten bommet på
  - flagg der studenten markerer et tema som vanskelig
  - intervall-repetisjon
  - Samlet øving per emne er med i v1 fra 30.11.2026 (FR-22).
- **Kvalitetskontroll:** En egen KI-modell som kontrollerer spørsmålene automatisk.
- **Bakgrunnsjobb:** Genereringen fortsetter når fanen lukkes.
- **Hosting:** Med bruksgrense (f.eks. 10 genereringer per døgn) og utgiftstak.
- **Konto:** Glemt passord. Endring av passord (FR-37) og sletting av konto (FR-38) er med i v1 fra 6.12.2026.
- **Bilder i PPTX:** Bildene inne i lysbildene sendes ikke til modellen, bare teksten. Studenten kan eksportere til PDF. PPTX og bilder er med i v1 fra 6.12.2026 (FR-8, FR-9), og ZIP-opplasting fra samme dag (FR-33).
- **Annet:**
  - Feide/SSO
  - andre KI-leverandører enn Anthropic
  - samlet score på tvers av emner

## 8. Suksessmål

**Hovedmål**
- **SM-1 Kjørbarhet:** Med en ny klone og README-en kjører hele kjerneflyten i testmodus uten API-nøkkel. Validerer FR-27 til FR-30.
- **SM-2 KI-kvalitet:** Testdokumentene kjøres med ekte modell. Gruppa vurderer hvert spørsmål manuelt, og minst 90 % av spørsmålene skal være relevante, ha riktig fasit og ikke være tvetydige. Resultatet dokumenteres med modell, dato og prompt-versjon. Validerer FR-9, FR-12 og NFR-7.
- **SM-3 Læringssløyfen virker:** Alle konsekvensene i FR-17 til FR-25 har automatiske tester som passerer. Det gjelder blant annet feilbank, to riktige på rad, nullstilling og regneeksemplene i FR-24.

**Delmål**
- **SM-4 Format:** Alle quizer fra testdokumentene har nøyaktig det valgte antallet spørsmål, tre ulike alternativer, ett riktig svar og ingen like spørsmål. Validerer FR-12 og FR-13.
- **SM-5 Tilgang:** Ingen bruker får tilgang til andres data ved å endre ID-er i URL-en. Det testes for alle sider. Validerer FR-3.
- **SM-6 Brukertest:** 3–5 medstudenter har testet appen, og funnene er dokumentert. Minst én av dem har tatt et påbegynt forsøk videre på mobil. Validerer FR-18 og NFR-1.
- **SM-7 Universell utforming:** Et automatisk verktøy (f.eks. axe) finner ingen brudd på WCAG 2.2 A/AA på noen side. En manuell test viser at hele kjerneflyten kan gjøres med bare tastatur og med skjermleser. Validerer NFR-8.
- **SM-8 KI-merking:** Alle sider som viser en quiz, har merkingen «Laget av KI». Validerer NFR-9.

**Motmål (skal ikke optimaliseres)**
- **SM-C1 Høy poengsum:** Lette spørsmål gir høye poengsummer uten læring. Dekningsgraden er vektet mot de vanskelige spørsmålene for å motvirke dette. Motvekt til SM-3.
- **SM-C2 Rask generering:** Raskere generering med svakere modell eller kortere prompt skal ikke gå på bekostning av SM-2.
- **SM-C3 Antall funksjoner:** Flere halvferdige funksjoner er ikke et mål. En stram, testet sløyfe veier tyngre. Motvekt til omfangspress.

## 9. Åpne spørsmål

Spørsmålene blokkerer ikke arkitektur eller stories. Gruppa avgjør dem i testfasen.

1. Hva er billigst og best: å sende hele PDF-en eller å hente ut teksten? Og holder Haiku 5.5 kvaliteten mot Sonnet 5.5? Begge deler avgjøres i testfasen.
2. Hvilke testdokumenter kan brukes uten å bryte opphavsretten?
3. Hvor lang er en typisk generering av 30 spørsmål? Svaret avgjør om grensen i FR-15 holder.

**Status 8.12.2026:**
1. PDF-en sendes hel (FR-9). Lysbilde-PDF-en og den skannede PDF-en ga like gode spørsmål som tekst-PDF-en, og den skannede hadde ikke gitt noe med uttrukket tekst. Haiku er ikke prøvd, fordi Sonnet nådde SM-2 med god margin. Se [ki-kvalitet-6-4.md](../../../implementation-artifacts/ki-kvalitet-6-4.md).
2. Gruppa lager testdokumentene selv og lisensierer dem med CC BY 4.0 (avklart 25.11.2026, story 2.1).
3. En generering av 30 spørsmål tar typisk 57 s og høyst rundt 65 s. Grensen på 120 sekunder i FR-15 holder (ki-kvalitet-6-4.md, avsnitt 5 og 8).

**Avklart i møtet 11.11:** Fristen er 15.12.2026 kl. 15:00. Dekningsgraden for et emne er snittet av notatene.

## 10. Antakelser bekreftet av gruppa

Gruppa bekreftet disse antakelsene i møtet 11.11.2026. De står som krav i kap. 4.

- §4.1 FR-1: Passordet må ha minst 8 tegn.
- §4.2 FR-4: Et emnenavn må være unikt per bruker.
- §4.4 FR-11: Standardvalg er middels og 10 spørsmål.
- §4.4 FR-14: Stegene i fremdriften er «Leser filen», «Lager spørsmål» og «Sjekker quizen».
- §4.4 FR-15: Grensen for timeout er 120 sekunder.
- §4.5 FR-18: En quiz har høyst ett påbegynt forsøk om gangen.
- §4.5 FR-20: En levert quiz kan tas på nytt som et nytt forsøk.
- §4.6 FR-22: En økt med «Øv på feil» lagres underveis som et forsøk, men vises ikke i historikken.
- §4.6 FR-23: Svar i «Øv på feil» og i nye forsøk på den opprinnelige quizen teller begge mot «to riktige på rad».
- §4.7 FR-24: Spørsmål som ikke er besvart i et levert forsøk, er ikke dekket.
- §4.8 FR-27: Mock-svar har 30 spørsmål per testdokument og vanskelighetsgrad, og appen bruker de første N.
- §4.8 FR-27: En ukjent fil i testmodus får mock-svarene for et standard testdokument, med en melding om det.
- §4.8 FR-28: Testbrukeren har ferdige eksempeldata.
