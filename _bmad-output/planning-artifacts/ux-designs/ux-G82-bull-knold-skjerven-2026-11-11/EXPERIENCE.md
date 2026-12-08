---
name: FåreQuiz
status: final
created: 2026-11-11
updated: 2026-12-08
sources:
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/prd.md
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/addendum.md
---

# FåreQuiz: hvordan appen virker

## Grunnlag

FåreQuiz er en responsiv webapp med ett grensesnitt. Studenten laster opp notater på PC og øver på mobilen (PRD §2.3). Sidene er Django-maler med Tailwind CSS og litt HTMX der siden må oppdateres uten ny innlasting: fremdriften under generering og lagring av svar. Alle sider skal også virke uten JavaScript, bortsett fra stegene i fremdriften.

Utseendet står i [DESIGN.md](DESIGN.md). Begrepene følger ordlisten i PRD-en (§3) nøyaktig, og FR-, NFR- og UJ-numrene viser til PRD-en.

## Informasjonsarkitektur

| # | Skjermbilde | Nås fra | Formål | Krav |
|---|---|---|---|---|
| S1 | Forside og logg inn | Åpne appen uten å være innlogget | Hero med «Registrer deg», tre informasjonskort, og e-post og passord under. Etter sletting av kontoen står «Kontoen er slettet.» øverst, og den får fokus (lagt til 6.12.2026). Øverst i innloggingskortet står «Første gang her? Du må lage en bruker før du kan logge inn.» med knappen «Registrer deg», og lenken «Har du ikke konto? Registrer deg» står fortsatt under skjemaet (lagt til 8.12.2026 etter brukertest 6.5, F4). | FR-2, FR-38 |
| S2 | Registrer | Lenke på S1 | Ny konto | FR-1 |
| S3 | **Oversikt** (startside) | Innlogging, logoen «FåreQuiz» | Alle emner med dekningsgrad, «Nytt emne». Etter sletting av et emne står en statusmelding øverst, og den får fokus. | FR-4, FR-25 |
| S4 | Emne | Kort på S3 | Notatene i emnet med dekningsgrad, «Last opp notat», «Gi nytt navn», «Slett emne». Etter sletting av et notat står en statusmelding øverst, og den får fokus. | FR-5, FR-6, FR-24, FR-25 |
| S5 | Vilkår (kort) | «Last opp notat» første gang, det vil si når brukeren ikke har noen notater ennå | Bekrefter at vilkårene er godtatt ved innlogging, og lenke til S15 | FR-7, NFR-9 |
| S6 | Last opp notat | «Last opp notat» på S4, eller etter S5 | Filvelger, formater og KI-varsel. Godtar også en ZIP-fil, med vanskelighetsgrad og antall for quizene i en egen gruppe «Quizer for en ZIP-fil» (endret 6.12.2026). Formatene er PDF, DOCX, TXT, PPTX, JPG og PNG, og hjelpeteksten sier «Fra PPTX brukes bare tekstbokser, tabeller og notater, ikke bilder, diagrammer eller SmartArt. Bilder fra iPhone må være JPEG, ikke HEIC.» `accept` har også `image/jpeg,image/png`, så iOS gjør om HEIC til JPEG (endret 6.12.2026). | FR-8, FR-33 |
| S7 | **Notat** | Kort på S4, eller etter opplasting | Dekningsgrad per nivå, «Øv på feil», «Lag ny quiz», kortet «Sammendrag og begreper» rett over quizlisten (FR-36, lagt til 6.12.2026), quizlisten og historikken. Hvert quizkort har en liten lenke «Slett quiz» etter «Ta quiz». Bare de tre nyeste quizene vises. De eldre står bak en lukket «Vis eldre quizer (N)», så «Lag ny quiz» og historikken ikke havner langt nede (lagt til 8.12.2026 etter brukertest 6.5, F5). Nederst «Slett notat» og «Endre notatnavn». Etter sletting av en quiz står en statusmelding øverst, og den får fokus (endret 6.12.2026). | FR-10, FR-11, FR-16, FR-22, FR-24, FR-26, FR-32, FR-34, FR-36 |
| S8 | Generering | «Lag quiz» på S7 | Stegene i fremdriften, timeout og «Prøv igjen» | FR-12 til FR-15 |
| S8b | Lager quizer og sammendrag (ZIP) | «Last opp» med en ZIP-fil på S6 | «N av M quizer og K av L sammendrag er klare.», og et kort per notat: «Venter», stegene fra S8 for notatet som er i gang, «Quizen er klar», eller feilteksten og «Prøv igjen». Over listen står «Hoppet over: video.mp4 (formatet støttes ikke), …». Quizene lages én om gangen. Når alle er klare og ingen filer er hoppet over, kommer man til S4. Ellers står «Gå til <emne>» nederst. Lagt til 6.12.2026. Hvert kort viser også sammendraget: «Sammendrag: venter», «Sammendrag: lages nå», «Sammendraget er klart», «Sammendrag: lag det på notatsiden» (notat fra før FR-36), eller «Sammendrag:» med feilteksten uten «Prøv igjen.» og knappen «Prøv sammendraget igjen». Alle quizene lages først, så sammendragene, så et sammendrag som henger, aldri holder igjen quizene. Et notat uten sammendrag telles ikke i L. Man kommer til S4 først når også sammendragene er klare (FR-36, 6.12.2026). | FR-33, FR-36 |
| S9 | **Ta quiz** | Quizkort på S7, eller etter S8 | Ett spørsmål om gangen | FR-17, FR-18, NFR-9 |
| S10 | Se over og lever | Etter siste spørsmål på S9 | Oversikt over besvarte og ubesvarte spørsmål, «Lever» | FR-17 |
| S11 | Resultat | Lever på S10 | Poengsum, riktig og feil uten fasit, lukkede «Vis riktige svar» og «Se fasit for feil svar», regelen om to riktige på rad, videre til «Øv på feil» | FR-19, FR-21, FR-35 |
| S12 | Øv på feil | Knapp på S4 (hele emnet), S7 eller S11 | Samme flyt som S9–S11 med spørsmålene i feilbanken. Resultatet viser fasiten for spørsmål som er lært, og har de samme lukkede boksene «Vis riktige svar» og «Se fasit for feil svar» som S11. | FR-22, FR-23, FR-35 |
| S13 | Slett emne | «Slett emne» på S4 | Bekreftelsesside som viser hva som slettes. Etter sletting kommer man til S3, som viser «Emnet «Webutvikling» er slettet.» én gang (endret 6.12.2026). | FR-6 |
| S13b | Slett notat | «Slett notat» på S7 | Bekreftelsesside som S13: notatet med fila, quizene, forsøkene, feilbanken og historikken. Etter sletting kommer man til S4, som viser «Notatet «HTML-forelesning» er slettet.» én gang. Lagt til 3.12.2026, meldingen 6.12.2026. | FR-10 |
| S13c | Slett quiz | «Slett quiz» på et quizkort på S7 | Bekreftelsesside som S13b: quizen med spørsmålene, og bare det som finnes av historikk (leverte forsøk), påbegynt forsøk og spørsmål i feilbanken og «Øv på feil». Notatet og de andre quizene påvirkes ikke. Etter sletting kommer man til S7, som viser «Quizen «Lett, 10 spørsmål» fra 3. desember 2026 er slettet.» én gang. En gammel S8-fane for quizen går til S7 med «Quizen er slettet.». Lagt til 6.12.2026. | FR-34 |
| S14 | Ikke funnet | Ukjent eller annen brukers ID | «Fant ikke siden», «Sjekk adressen, eller gå tilbake til Oversikt.» og knappen «Gå til Oversikt» | FR-3 |
| S1b | Personvern ved innlogging | Vises én gang, første gang brukeren logger inn og ikke har godtatt personvern | Egen side (ikke dialog, endret 1.12.2026): notater går til KI-tjenesten, ansvar for personopplysninger, lenke til S15. Knappen «Jeg har forstått og godtar» lagrer tidspunktet. | FR-7, NFR-3 |
| S6b | Opplasting pågår | «Last opp» på S6 | Filnavn, fremdrift som reiserute og beskjed om å ikke lukke fanen | FR-8 |
| S6c | Opplasting avbrutt | Fanen lukket eller nettet brutt under opplasting | «Opplastingen ble avbrutt. Filen er ikke lagret.» Ingen notat lagres. | FR-8 |
| S15 | Personvernerklæring | Lenke på S1 og i S1b | Hva vi lagrer, hvorfor, hvem vi deler med, hvor lenge, og hvilke rettigheter du har | NFR-3 |
| S16 | Nytt emne | «Nytt emne»-boksen på S3 | Emnenavn, valgfrie notater (som S6) og «Opprett emne». Tomt navn gir feilmelding. | FR-4, FR-8 |
| S17 | Konto | «Konto» i «Meny» | E-posten man er logget inn med, skjemaet «Endre passord» (nåværende passord, nytt passord og gjenta nytt passord) og nederst overskriften «Slett konto» med «Sletter alt innholdet ditt. Kan ikke angres.» og «Slett konto» som rød boks. For testbrukeren (FR-28) står bare «Testbrukeren kan ikke endre passord eller slettes.» i stedet for skjemaet og boksen. S17 og S18 kan åpnes før vilkårene er godtatt. Etter at passordet er endret, står «Passordet er endret.» øverst, og den får fokus. Brukeren er fortsatt innlogget. Lagt til 6.12.2026. | FR-37, FR-38 |
| S18 | Slett konto | «Slett konto» på S17 | Bekreftelsesside som S13: kontoen med alt innhold i FåreQuiz, det vil si alle emnene, notatene med filene, quizene, forsøkene og historikken, feilbanken, sammendragene og ZIP-opplastingene. Brukeren skriver passordet sitt for å bekrefte. Feil passord gir en feilmelding, og ingenting slettes. Etter sletting er brukeren logget ut og kommer til S1, som viser «Kontoen er slettet.» én gang. Lagt til 6.12.2026. | FR-38 |

**Navigasjon:** Toppfeltet er mørkt og viser «FåreQuiz» (lenke til S3) til venstre. Til høyre står «‹ Tilbake», «Meny» og «Logg ut». «Tilbake» er en vanlig lenke til forelderen i hierarkiet (Emne → Oversikt, Notat og Last opp → emnet, Quiz, Se over og lever, Resultat, Øv på feil, Slett notat og Slett quiz → notatet, Konto → Oversikt, Slett konto → Konto), med `aria-label` som sier hvor, for eksempel «Tilbake til Webutvikling». Den virker uten JavaScript og vises ikke på S3. «Meny» er en rullgardinmeny (`<details>`, uten JavaScript) med Oversikt, Nytt emne, Konto og Personvernerklæring (Konto lagt til 6.12.2026). Siden man står på, er markert og har `aria-current="page"`. Tilbake, Meny og Logg ut vises på alle sider etter innlogging, men ikke for en utlogget besøkende på S1, S2 og S15. Under toppfeltet står en brødsmulesti, for eksempel «Emner › Webutvikling › HTML-forelesning». Når testmodus er på, ligger testmodus-banneret mellom toppfeltet og brødsmulestien på alle sider.

**Endret 23.11.2026:** Tidligere sto det at appen ikke skulle ha sidemeny eller hamburgermeny, fordi strukturen bare er tre nivåer dyp. Den beslutningen er reversert etter ønske fra gruppa. «Øv på feil» står ikke i menyen, fordi feilbanken hører til hvert notat, og øving startes fra notatet eller emnet (se «Valgt bort»). «Tilbake» går til forelderen og ikke til forrige side i nettleserhistorikken, slik at den virker uten JavaScript og sier hvor den fører. Prototypen bruker `history.back()` fordi toppfeltet der er felles for alle skjermbildene.

**Navigasjonspanel (lagt til 3.12.2026, tilbakemelding fra Magnus):** På brede skjermer (fra `lg`, 1024px) har alle sider for innloggede brukere et panel til venstre med emnene. Under hvert emne står notatene, og under hvert notat quizene, med samme tekst som quizkortene på S7 («Lett, 10 spørsmål»). Emnenavnet lenker til S4, notatnavnet til S7, og en quiz til quizkortet på S7 (`/notater/<id>/#quiz-<id>`). Slik kan studenten hoppe rett til et notat i et annet emne uten å gå via Oversikt og emnesiden. Emner og notater kan åpnes og lukkes med en pil (`<details>`, uten JavaScript). Emnet og notatet man står i, er åpne og markert, og alt annet er lukket. Lenken til siden man står på (S4 eller S7) har `aria-current="page"`. Et emne eller notat man står under, men ikke på, for eksempel emnet på S7 eller notatet på S9, har `aria-current="location"` (endret av Magnus 3.12 etter review). En quizlenke tar studenten til quizkortet, og kortet havner ikke under toppfeltet, fordi `scroll-padding-top` er satt. På S8–S12 avgjør omfanget hva som er åpent: notatet og emnet, eller bare emnet ved øving for hele emnet. Hva som er åpent, lagres ikke. Uten emner står «Ingen emner ennå» og en lenke til «Nytt emne». *Søk (lagt til 6.12.2026):* Over emnelista står feltet «Søk i emner og notater». Søket gjelder emnenavn og notatnavn, ikke quiztekstene. Mens studenten skriver, vises bare emnene og notatene som passer. Søket skiller ikke mellom store og små bokstaver og ser bort fra aksenter. Æ, ø og å kan også skrives «ae», «o» eller «oe» og «a» eller «aa», så «ovelse» og «oevelse» finner «Øvelse», og «aarsregnskap» finner «årsregnskap». Et emne vises hvis emnet selv eller et av notatene passer, og et emne eller notat som passer, vises med alt under seg, også quizene. Det som passer, åpnes. Under feltet står «N treff», der N er antall emne- og notatrader som selv passer (et emne som vises bare fordi et notat passer, telles ikke), eller «Ingen treff». Linja oppdateres litt etter siste tastetrykk, mens filtreringen skjer med en gang. Når feltet tømmes, med Esc eller ved å slette teksten, vises alt igjen, og det som var åpent før søket, er åpent igjen. Det man åpnet eller lukket selv under søket, blir ikke tatt vare på. Uten JavaScript vises ikke feltet, og panelet er som før. Uten emner er det ikke noe søkefelt. Panelet vises ikke for utloggede, på S1b eller under `lg`, der siden er som før. Menyen i toppfeltet er uendret, og det er ingen hamburgermeny. Sorteringen er den samme som ellers.

**Bekreftelser og vilkår** vises som egne sider (S1b, S5, S13, S13b, S13c, S18 og «Meld som feil»), ikke som popup-vinduer. Brukeren må bekrefte vilkårene på S1b før hen kommer videre. **Endret 1.12.2026 (designløkka):** S1b var tegnet som en modal med fokusfelle og `aria-modal`, men er en vanlig side. En modal ville vært en endring i funksjon, og siden virker nå uten JavaScript.

**Sortering:** Emner sorteres alfabetisk. Notater, quizer og historikk sorteres med det nyeste først.

## Tone og språk

Teksten i appen er på norsk bokmål og bruker «du». Den er kort og saklig, uten utropstegn og uten emojier. Riktig og feil sies rett ut.

| Gjør | Ikke gjør |
|---|---|
| «7 av 10 riktige» | «Supert! Du fikk 7 av 10! 🎉» |
| «3 spørsmål er lagt i feilbanken.» | «Oops, du bommet på noen!» |
| «Lært. Riktig svar var: …» | «Gratulerer, du har mestret spørsmålet!» |
| «Filen er over 50 MB. Velg en mindre fil.» | «Feil ved opplasting» |
| «Formatet støttes ikke. Bruk PDF, DOCX, TXT, PPTX, JPG eller PNG.» | «Ugyldig fil» |
| «Bildet er for stort eller detaljert. Prøv et mindre bilde.» (et bilde som er for stort for KI-tjenesten, også etter nedskalering) | «Del opp notatet» for ett bilde |
| «Genereringen tok for lang tid. Filen er lagret, så du kan prøve igjen.» | «Timeout (504)» |
| «Du har ikke svart på spørsmål 4 og 7.» | «Skjemaet er ufullstendig» |
| «Ingen notater ennå. Last opp det første.» | «Her var det tomt!» |
| «Laget av KI (modellnavnet). Spørsmålene kan inneholde feil.» Modellnavnet hentes fra quizen (NFR-7), og står ikke fast i teksten. | Å skjule modellnavnet eller kalle det «smart quiz» |

## Komponentmønstre

Her står hvordan komponentene oppfører seg. Utseendet står i DESIGN.md under «Komponenter».

| Komponent | Brukes på | Regler |
|---|---|---|
| Emnekort | S3 | Hele kortet er en lenke til S4. Viser emnenavn, antall notater og dekningsgrad i prosent med stolpe. Et emne uten notater viser «Ingen notater» i stedet for prosent (FR-25). |
| Gi nytt navn | S4 | Skjema på emnesiden, som åpnes med knappen «Gi nytt navn». Feltet har emnets nåværende navn. Samme feilmeldinger som ved nytt emne (FR-4, FR-5). Knappen er «Lagre navn». Lagring endrer bare navnet, ikke notater eller historikk. |
| Notatkort | S4 | Lenke til S7. Viser filnavn, opplastingsdato, dekningsgrad og antall spørsmål i feilbanken. |
| Quizkort | S7 | Viser vanskelighetsgrad, antall spørsmål, dato og KI-merke. Har et påbegynt forsøk merket «Påbegynt – spørsmål 5 av 10», og knappen er «Fortsett». Ellers er knappen «Ta quiz» eller «Ta på nytt» (FR-18, FR-20). Etter de tre nyeste står «Vis eldre quizer (N)», en lukket boks (`<details>`) med resten av kortene. Den er lukket også når en eldre quiz er påbegynt, fordi en ny quiz starter av seg selv og «Fortsett der du slapp» står på S3. En lenke til en quiz i boksen, for eksempel fra navigasjonspanelet, åpner den (`static/js/notat.js`). Lagt til 8.12.2026 etter brukertest 6.5, F5. |
| Sammendrag og begreper | S7, S8b | Kortet står rett over quizlisten på S7. Ferdig: merket «Laget av KI» med modellnavnet og «Kan inneholde feil.», så opptil 6 korte avsnitt og «Begreper» som en liste med begrep og forklaring. Et sammendrag fra testmodus er merket «Testmodus: sammendraget er laget av appen fra de første setningene i notatet, ikke av KI.» Sammendraget kan ikke redigeres eller slettes alene. Det lages automatisk etter opplasting, uten at studenten trykker noe (FR-36, lagt til 6.12.2026). |
| Skjema for ny quiz | S7 | Vanskelighetsgrad er en gruppe med tre radioknapper (lett, middels, vanskelig). Middels er valgt på forhånd. Antall er et tallfelt (min 5, maks 30, standard 10) med forklarende tekst. Knappen er «Lag quiz» (FR-11). |
| Fremdrift | S8 | Tre steg i en liste: «Leser filen», «Lager spørsmål», «Sjekker quizen». Hvert steg er markert som ferdig, pågår eller venter med både ikon og tekst. Knappen er låst så lenge genereringen pågår (FR-14). |
| Spørsmålsvisning | S9, S12 | Teksten «Spørsmål 3 av 10» og en stolpe øverst, med en reiserute der en miniversjon av fåret i ballongen flyr langs ruten, og et flagg i enden. Fåret er dekorativt, og teksten gir den samme informasjonen. Spørsmålet står på et flashcard midt på siden, og de tre svaralternativene står under kortet. Svaralternativet får en tydelig hover-markering (`card-hover`, kant og løft), så det kjennes klikkbart (FR-17). Under står «Forrige» og «Neste». Svaret lagres når studenten trykker «Neste» eller «Forrige» (FR-18). Studenten kan gå videre uten å svare, og ubesvarte spørsmål vises på S10. |
| Oversikt før levering | S10 | Ett nummer per spørsmål, merket «Besvart» eller «Ikke besvart», og hvert nummer er en lenke til spørsmålet. Radene er like bokser i et kort (✓ eller !), i to kolonner fra `md`. «Lever» er låst til alle er besvart, og en tekst forteller hvilke som mangler (FR-17). |
| Resultatliste | S11, S12 | Poengsummen i et kort øverst. Hvert spørsmål står i sitt eget kort med spørsmålsteksten, svaret studenten valgte og merket Riktig eller Feil. Feil svar har rød kant til venstre. Fasiten vises ikke i lista (FR-19). I «Øv på feil» vises fasiten for spørsmål som akkurat ble lært (FR-23). Etter lista står «Vis riktige svar» når minst ett svar var riktig, og «Se fasit for feil svar» når noe var feil (FR-35). Så lenge noe ligger i feilbanken, forklarer poengkortet at et spørsmål forsvinner fra feilbanken først etter to riktige svar på rad (FR-23, brukertest 6.5). |
| Vis riktige svar | S11, S12 | En lukket boks (`<details>`) etter svarlista, bare når minst ett svar var riktig. Åpnes med klikk, Enter eller mellomrom, uten JavaScript. Teksten viser antallet riktige, for eksempel «Vis riktige svar (3)». Inne står ett kort per riktig svar med grønn kant, spørsmålet, «Ditt svar var riktig» og «Begrunnelse». Et meldt spørsmål har merknaden «Du har meldt spørsmålet som feil eller uklart, så begrunnelsen kan være feil.» Å åpne boksen endrer ikke feilbanken (FR-35, lagt til 6.12.2026, endret 8.12.2026 etter brukertest 6.5, F2). |
| KI-merke | S7, S9, S10, S11, S12 | I lister står den korte teksten «Laget av KI». På quizsidene (S9–S12) står den fulle teksten med modellnavn og advarsel øverst. Merket er tekst og ikke bare et ikon, og det kan ikke lukkes (NFR-9). Maskinlesbar merking: hver quiz lagres med feltet `ki_generert=true`, modellnavn og prompt-versjon (NFR-7). Det vises ikke i grensesnittet, men er del av dataene (KI-forordningen art. 50(2)). |
| Dekningsvisning | S3, S4, S7 | Stolpe med prosent som tekst. På S7 står totalen øverst og lett, middels og vanskelig under, med vektingen forklart: «Vanskelige spørsmål teller mest (50 %)» (FR-24). |
| Historikk | S7 | En tabell med dato, quiz (vanskelighetsgrad og antall) og poengsum, nyeste først. På mobil vises hver rad som et lite kort i stedet for en tabell (FR-26). |
| Filvelger | S6 | En vanlig `<input type="file">` med etikett, og ingen dra-og-slipp (WCAG 2.5.7). Godkjente formater og maks størrelse står over feltet, og at fra PPTX brukes bare tekstbokser, tabeller og notater, ikke bilder, diagrammer eller SmartArt. Filen sjekkes i nettleseren før opplasting (endelse og størrelse) og alltid på serveren, der også innholdet sjekkes: et bilde som ikke kan leses, eller en fil som bare har fått endelsen .pptx, får samme feil som feil format (FR-8, endret 6.12.2026). |

## Tilstander

| Tilstand | Skjermbilde | Hva som vises |
|---|---|---|
| Ingen emner | S3 | «Nytt emne»-boksen, og under den et lyst kort med «Ingen emner ennå. Opprett ditt første emne.» og en setning om hva man gjør videre. |
| Ingen notater | S4 | Et lyst kort med «Ingen notater ennå. Last opp det første.» og «Når notatet er lastet opp, kan du lage en quiz på det.», og knappen «Last opp notat». |
| Notat uten quiz | S7 | Kortet «Lag ny quiz» står øverst, rett under tittelen, med teksten «Lag en quiz for å komme i gang». Dekningsgraden viser «Ingen dekningsgrad» (story 7.1). |
| Genereringen pågår | S8 | Fremdriftssteg og låst knapp. Fremdriften meldes til skjermleser, for eksempel «Lager spørsmål». |
| Timeout | S8 | Feilmelding og knappen «Prøv igjen», som bruker samme fil og samme valg (FR-15). |
| Feil format to ganger | S8 | «Klarte ikke å lage en gyldig quiz. Prøv igjen, eller velg færre spørsmål.» Ingen quiz lagres (FR-13). |
| Avvist fil | S6 | Feilmeldingen står ved filvelgeren, og fokus flyttes dit (FR-8). |
| Avvist ZIP | S6 | En ZIP som ikke kan åpnes, har over 50 filer, er over 500 MB utpakket eller ikke har noen gyldige filer, gir en feilmelding ved filvelgeren, som en avvist fil. Ingenting lagres (FR-33). |
| Én quiz feiler | S8b | Kortet for notatet viser feilteksten fra S8 og «Prøv igjen». De andre quizene lages videre (FR-33). |
| Sammendraget lages | S7 | «Lager sammendrag …» og «Det kan ta opptil to minutter. Forlater du siden, fortsetter det når du kommer tilbake.» Resten av siden kan brukes som vanlig, og en quiz kan lages samtidig. Uten JavaScript står det at JavaScript må være på (FR-36). |
| Sammendraget feilet | S7, S8b | Feilteksten fra S8 for koden, men for `format` og `for_lite_innhold` med «sammendrag» i stedet for «quiz», og «Prøv igjen». Quizene påvirkes ikke (FR-36). |
| Notat uten sammendrag | S7 | Et notat fra før sammendragene kom: «Notatet har ikke sammendrag ennå.» og knappen «Lag sammendrag» (FR-36). |
| Påbegynt forsøk | S7, S9 | Quizkortet viser «Påbegynt» og knappen «Fortsett». S9 åpnes på første ubesvarte spørsmål (FR-18). |
| Ikke alle besvart | S10 | «Lever» er låst, og en tekst sier hvilke spørsmål som mangler. |
| Tom feilbank | S4, S7, S11 | «Øv på feil» er låst og viser «Ingen spørsmål i feilbanken» (FR-22). |
| Alt lært i en økt | S12 resultat | «Alle spørsmålene er lært. Feilbanken er tom.» og lenke tilbake til notatet. |
| Feil innlogging | S1 | «Feil e-post eller passord.» Teksten er den samme uansett hva som var feil (FR-2). |
| Økt utløpt | S1 | «Du er logget ut. Logg inn igjen for å fortsette.» Etter innlogging åpnes spørsmålet du var på, med de lagrede svarene (UJ-3, FR-18). Det er ingen egen side for dette i v1. |
| E-posten finnes alt | S2 | «Det finnes allerede en konto med denne e-posten.» (FR-1). |
| Annen brukers data | S14 | Siden «Fant ikke siden» med statuskode 404 (FR-3). |
| Testmodus | Alle | Testmodus-banneret vises. På S1 står i tillegg testbrukerens e-post og passord (FR-28). |
| Opplasting pågår | S6b | Filnavn og fremdrift som reiserute. «Last opp» er låst, og det står at fanen ikke bør lukkes. |
| Opplasting avbrutt | S6c | «Opplastingen ble avbrutt. Filen er ikke lagret. Last opp på nytt.» Ingen notat lagres (FR-8). |
| Personvern ikke godtatt | S1b | Vilkårssiden vises etter innlogging, og brukeren kommer ikke videre før den er bekreftet. |
| Ugyldig e-post eller kort passord | S2 | Feilmelding ved feltet, for eksempel «Passordet må ha minst 8 tegn.», og fokus flyttes dit (FR-1). |
| Emnenavn tomt eller tatt | S3, S4 | «Navnet kan ikke være tomt.» eller «Du har allerede et emne med dette navnet.» ved feltet, og fokus flyttes dit (FR-4). Samme gjelder nytt navn (FR-5), når det er avgjort hvordan det vises. |
| Ingen forsøk | S7 | «Ingen forsøk ennå. Ta en quiz for å se historikken.» i et lyst kort der historikken skulle stå (FR-26). |
| KI-tjenesten svarer ikke | S8 | «KI-tjenesten svarte ikke. Prøv igjen.» og knappen «Prøv igjen», som bruker samme fil og valg (FR-12, FR-15). |
| Ingen fil valgt | S6 | «Velg en fil først.» ved filvelgeren, og fokus flyttes dit (FR-8). |

## Interaksjon

- Studenten klikker eller trykker for å gjøre noe. Alle handlinger er vanlige lenker, knapper eller skjemaer.
- **Quiz med tastatur:** Tab flytter til alternativgruppen. Piltastene velger alternativ, og et alternativ kan også velges med mellomrom. Enter eller Tab til «Neste» går videre. Det er ingen egne hurtigtaster, så det er ingenting å lære.
- **Lagring:** Et svar lagres når studenten går til et annet spørsmål. Det finnes ingen egen «Lagre»-knapp. Lukker studenten fanen, er alle svar fram til forrige spørsmål lagret, og det siste valget også hvis HTMX rakk å sende det.
- **Sletting** skjer bare via bekreftelsessidene S13, S13b og S13c, der studenten trykker «Slett emnet og alt innhold», «Slett notatet og alt innhold» eller «Slett quizen». Det er ingen popup og ingen angring. Siden man kommer til etterpå (S3, S4 eller S7), viser en statusmelding øverst, for eksempel «Notatet «HTML-forelesning» er slettet.». Meldingen står i et hvitt kort med grønn stripe, som «Lært» på S12, og vises bare én gang. Kontoen slettes på S18 med «Slett kontoen og alt innhold», etter at brukeren har skrevet passordet sitt. Da logges brukeren ut og kommer til S1 med «Kontoen er slettet.». *(Endret 3.12.2026: S13b for å slette et notat. Endret 6.12.2026: statusmeldingen etter sletting, S13c for å slette en quiz og S18 for å slette kontoen.)*
- **Forbudt:** dra-og-slipp som eneste måte å gjøre noe på, informasjon som bare vises når man holder musepekeren over, tidsgrenser i quizen, automatiske popup-vinduer, karuseller og animasjoner som ikke kan slås av.

## Tilgjengelighet

Appen følger WCAG 2.2 nivå A og AA (NFR-8). Kontrastkravene står i DESIGN.md. Her står krav til oppførsel, først for alle sider og deretter per skjermbilde.

**Alle sider:**
- `<html lang="no">` og en unik `<title>` per side, for eksempel «HTML-forelesning – Webutvikling – FåreQuiz» (2.4.2, 3.1.1).
- En lenke «Hopp til innhold» er det første fokuserbare elementet (2.4.1).
- Overskriftene følger rekkefølgen h1 → h2 uten hopp. Det er én h1 per side.
- Fokusringen er alltid synlig. Toppfeltet ligger ikke over fokusert innhold, fordi `scroll-padding-top` er satt til høyden på toppfeltet (2.4.7, 2.4.11).
- Tab-rekkefølgen følger leserekkefølgen.
- Toppfeltet, brødsmulestien og testmodus-banneret ligger på samme sted på alle sider (3.2.3, 3.2.6).
- Siden virker ved 320px bredde og 200 % tekstforstørrelse uten vannrett rulling (1.4.4, 1.4.10).
- Respekterer `prefers-reduced-motion`. Appen har nesten ingen animasjon.

**Per skjermbilde:**

| Skjermbilde | Krav som må sjekkes |
|---|---|
| S1 Logg inn, S2 Registrer | Feltene har `<label>` og `autocomplete="email"` / `current-password` / `new-password`. Innliming og passordbehandlere er tillatt, og det er ingen CAPTCHA (3.3.8). Feilmeldinger står over skjemaet, er koblet til feltet med `aria-describedby`, og fokus flyttes til dem (3.3.1). |
| S3 Oversikt, S4 Emne | Kortene er lenker med tydelig tekst, for eksempel «Webutvikling, 4 notater, dekningsgrad 62 %». Dekningsstolpen har `role="img"` med prosent i `aria-label`, eller er skjult for skjermleser når prosenten allerede står som tekst (1.1.1). Etter sletting (S13 eller S13b) står en statusmelding øverst i innholdet, med `role="status"`, og den får fokus, så skjermleseren leser den opp (4.1.3). Meldingen vises bare én gang. |
| S5 Vilkår | Bekreftelsen er vanlig tekst på siden. Vilkårsteksten står i S1b og i S15, ikke i en rulleboks, og nevner KI-tjenesten (Anthropic), ansvaret for personopplysninger og at quizene kan inneholde feil (FR-7, NFR-9). |
| S6 Last opp | Filvelgeren har synlig etikett og hjelpetekst om formater og størrelse koblet med `aria-describedby`. Det er ingen dra-og-slipp (2.5.7). Feil meldes med `role="alert"` (4.1.3). |
| S7 Notat | Radioknappene for vanskelighetsgrad ligger i `<fieldset>` med `<legend>`. Tallfeltet har `min` og `max` og en feilmelding i tekst. Historikken er en ekte `<table>` med `<th scope>` på store skjermer. Låste knapper har `aria-disabled` og en forklaring. «Slett quiz» på kortet har en skjult tekst med quizen og datoen, for eksempel «Slett quiz Lett, 10 spørsmål, laget 3. desember 2026», så to like quizer kan skilles (2.4.4). Den er minst 44px høy. Etter sletting av en quiz har meldingen øverst `role="status"` og får fokus (4.1.3). *Sammendrag og begreper (6.12.2026, FR-36):* Kortet er en `<section>` med `<h2>`. Bare en kort statuslinje ligger i en `aria-live="polite"`-region: «Lager sammendrag …», og når det er ferdig, «Sammendraget er klart.» for skjermleser. Selve sammendraget står utenfor regionen, så det ikke leses opp i sin helhet. En feil leses opp med `role="alert"`, men fokus flyttes ikke, fordi studenten kan være et annet sted på siden. Avsnittene og begrepene får `lang` når notatet ikke er på norsk (3.1.2). Begrepene står i en `<dl>` med `<dt>` og `<dd>` (1.3.1). «Prøv igjen» har en skjult tekst, «Prøv igjen å lage sammendraget». Får siden ikke kontakt med serveren, står «Fikk ikke kontakt med serveren. Last inn siden på nytt.» i regionen, og hjelpeteksten byttes med lenken «Last inn siden på nytt». |
| S8 Generering | Fremdriften ligger i en `aria-live="polite"`-region, og hvert nytt steg leses opp. Timeout og feil leses opp med `role="alert"`, og fokus flyttes til «Prøv igjen» (4.1.3). |
| S8b Lager quizer og sammendrag (ZIP) | Bare en kort statuslinje ligger i `aria-live="polite"`-regionen, for eksempel «css: Quizen er klar. 2 av 3 quizer og 0 av 3 sammendrag er klare.» eller «css: Lager sammendrag. 3 av 3 quizer og 1 av 3 sammendrag er klare.» Kortene står utenfor regionen, og bare kortet som er endret, byttes. Hvert kort har notatnavnet som overskrift. Når en quiz feiler, leses feilen opp med `role="alert"`, og fokus flyttes til «Prøv igjen», som på S8. «Prøv igjen» har en skjult tekst med notatnavnet. «Hoppet over» står utenfor regionen (4.1.3). Forlates siden, stopper køen, og den fortsetter når siden åpnes igjen. «Lag quiz» og «Se fremdriften» på S7 går hit når notatets quiz lages fra en ZIP. Når et sammendrag feiler, leses feilen opp med `role="alert"` bare når den er ny, og fokus flyttes ikke. En quizfeil leses ikke opp på nytt når sammendraget i samme kort endres. «Prøv sammendraget igjen» har en skjult tekst med notatnavnet (FR-36). |
| S9 Ta quiz, S12 Øv på feil | Alternativene er ekte radioknapper i `<fieldset>`, og `<legend>` er spørsmålsteksten. Hvert spørsmål har `lang` satt til notatets språk når det ikke er norsk (3.1.2). «Spørsmål 3 av 10» er tekst og ikke bare en stolpe. Fokus flyttes til spørsmålet når studenten trykker «Neste». Quizen har ingen tidsgrense (2.2.1). KI-merket står i teksten og leses opp før spørsmålet (NFR-9). |
| S10 Se over og lever | Ubesvarte spørsmål er lenker med teksten «Spørsmål 4 – ikke besvart». Låst «Lever» har en synlig forklaring. |
| S11 Resultat, S12-resultat | Poengsummen leses opp som tekst, for eksempel «7 av 10 riktige». Riktig og feil vises med ikon, ordet «Riktig» eller «Feil» og farge, aldri bare farge (1.4.1). Ikonene har `aria-hidden`, fordi ordet står ved siden av. «Vis riktige svar» er en ekte `<details>`/`<summary>`: den nås med Tab og åpnes med Enter eller mellomrom (2.1.1), skjermleseren sier om den er åpen eller lukket (4.1.2), og innholdet er skjult også for skjermleser til den er åpnet. Pilen ▸ har `aria-hidden`. Summary er minst 44px høy. Den står etter svarlista, så fasiten aldri leses opp før studenten har bedt om den. axe kjøres med boksen åpen på S11 og S12, også på 320px, og den testes med både Enter og mellomrom. |
| S13 Slett emne | Siden sier nøyaktig hva som slettes, for eksempel «4 notater, 9 quizer og all historikk». «Avbryt» kommer før «Slett» i tab-rekkefølgen. Etter sletting har meldingen på S3 `role="status"` og får fokus, så skjermleseren leser den opp (4.1.3). |
| S13b Slett notat | Som S13. Siden sier hva som slettes, for eksempel «notatet med fila, 2 quizer, forsøkene, feilbanken og all historikk for notatet». «Avbryt» kommer før «Slett» i tab-rekkefølgen. Etter sletting har meldingen på S4 `role="status"` og får fokus, som for S13. |
| S13c Slett quiz | Som S13b. Siden sier hva som slettes, for eksempel «quizen med de 10 spørsmålene, historikken for quizen med 2 leverte forsøk og forsøket som er påbegynt». Den nevner bare det som finnes, og sier at notatet og de andre quizene ikke påvirkes. «Avbryt» kommer før «Slett quizen» i tab-rekkefølgen. Etter sletting har meldingen på S7 `role="status"` og får fokus. |
| S17 Konto | Som S2: feltene har `<label>` og `autocomplete="current-password"` eller `new-password`, og innliming og passordbehandlere er tillatt (3.3.8). Feilene står i en rød ramme øverst i skjemakortet, med `role="alert"`, og får fokus. Hvert felt med feil har `aria-invalid` og er koblet til feilen sin med `aria-describedby` (3.3.1). «Nytt passord» har hjelpeteksten «Minst 8 tegn.». Etter endringen har meldingen øverst `role="status"` og får fokus (4.1.3). «Konto» i menyen har `aria-current="page"`. |
| S18 Slett konto | Som S13. Siden sier hva som slettes og at det ikke kan angres. Passordfeltet har `<label>` og `autocomplete="current-password"`. En feil står over feltet, får fokus og er koblet til feltet med `aria-describedby`. «Avbryt» kommer før «Slett kontoen og alt innhold» i tab-rekkefølgen. Etter sletting har meldingen på S1 `role="status"` og får fokus (4.1.3). |
| S14 Ikke funnet | Siden har en h1 «Fant ikke siden» og knappen «Gå til Oversikt». Den sier ikke om dataene finnes (FR-3). |
| Navigasjonspanelet (fra `lg`) | Panelet er en `<nav aria-label="Emner og notater">` som står før `main`, etter toppfeltet. «Hopp til innhold» er fortsatt første fokus og hopper over panelet (2.4.1). Navnet er en lenke foran `<details>`, ikke inne i `<summary>`, så det ikke blir et interaktivt element inni et annet (4.1.2). `<summary>` har pilen og teksten «Notater i …» eller «Quizer i …» for skjermleser, og sier om lista er åpen. Pilen er et tegn i en `<span aria-hidden="true">`, ikke generert innhold, så den leses aldri opp. Lenken til siden man står på (S4 eller S7), har `aria-current="page"`. Et emne eller notat man står under, men ikke på, har `aria-current="location"`. Begge vises med kant og halvfet skrift, ikke bare farge (1.4.1). Pilen er 24px bred, og radene er omtrent 32px høye (2.5.8). Et anker som `#quiz-<id>` havner ikke under toppfeltet, fordi `scroll-padding-top` er satt på `html` (2.4.11). Søkefeltet er `type="search"` med en synlig `<label>` (1.3.1, 2.5.3), og linja under har `aria-live="polite"`, så antall treff og «Ingen treff» leses opp (4.1.3). Esc tømmer feltet. Filtreringen skjuler med `hidden`, så det skjulte leses ikke opp og kan ikke få fokus. Innholdskolonnen flytter seg ikke når panelet blir kortere. |

**Test (SM-7):** axe DevTools eller Lighthouse kjøres på alle skjermbildene: S1–S18, S1b, S6b, S6c, S13b og S13c. Deretter testes kjerneflyten UJ-1 manuelt, med bare tastatur og med skjermleser (NVDA på Windows eller VoiceOver på mobil).

## Responsivt og plattform

| Bredde | Oppførsel |
|---|---|
| `< md` (under 768px) | Én kolonne med 16px marg. Knappene i quizen («Forrige», «Neste» og «Lever») er like brede som skjermen og står nederst i innholdet, ikke fast i bunnen. Historikken vises som kort. Brødsmulestien viser bare forrige nivå, for eksempel «‹ Webutvikling». |
| `≥ md` | Innholdet er sentrert med maks bredde 768px. Historikken vises som tabell. Quizknappene står på én linje. |
| `≥ lg` (fra 1024px) | Navigasjonspanelet står til venstre (240px), og innholdet har fortsatt maks bredde 768px, sentrert i resten av bredden. Panelet følger med når siden rulles, og ruller selv når det er høyere enn vinduet. Toppfeltet og testmodus-banneret har full bredde som før. Bunnteksten står i innholdskolonnen, rett under innholdet. *(Lagt til 3.12.2026.)* |

Minste bredde som støttes er 320px (WCAG 1.4.10), og PRD-ens 360px (NFR-1) er dermed dekket. Det finnes ingen egen mobilapp.

## Inspirasjon og det vi har valgt bort

Gruppa har ikke nevnt forbilder. Det som er valgt bort, følger av ordene «effektiv, enkel, seriøs»:

- **Valgt bort: konfetti, lyder og maskoter.** Fremgangen vises med markører som peker mot «lært» (FR-23), ikke med belønninger som ikke har med læringen å gjøre. Designet er ikke begrunnet i PRD-en, men er en designbeslutning, og den kan endres av gruppa.
- **Valgt bort: tidsgrense per spørsmål.** Den gir stress, er et WCAG-problem (2.2.1) og passer ikke med at Tore skal kunne bli avbrutt.
- **Valgt bort: alle spørsmål på én side.** Gruppa valgte ett spørsmål om gangen, fordi det passer bedre på mobil.
- **Valgt bort i v1: «Øv på feil»-kort på S3.** Feilbanken hører til hvert notat (PRD og arkitekturen, AD-16), og en øvingsøkt gjelder ett notat. «Øv på feil» startes derfor fra notatet (S7) og fra resultatet (S11). Avgjort 23.11.2026. *(Endret 30.11.2026, gruppemøtet 29.11, D2: øving for hele emnet startes fra emnesiden (S4), med feilbankene til alle notatene i emnet, FR-22. Oversikten (S3) har fortsatt ikke noe «Øv på feil»-kort.)*

## Nøkkelflyter

### Flyt 1: Første quiz (Tore, 2. år, på PC kvelden etter forelesningen). Realiserer UJ-1.

1. Tore registrerer seg på S2. S1b viser vilkårene, og han trykker «Jeg har forstått og godtar». Han kommer til S3: «Ingen emner ennå».
2. Han oppretter «Webutvikling», åpner emnet (S4) og trykker «Last opp notat».
3. Det er første opplasting, så S5 bekrefter at vilkårene er godtatt. Han trykker «Gå videre til opplasting».
4. På S6 velger han `html-forelesning.pdf` (2 MB) og laster opp. Han kommer til S7.
5. Han lar middels og 10 spørsmål stå og trykker «Lag quiz». S8 viser stegene «Leser filen ✓ → Lager spørsmål … → Sjekker quizen».
6. S9 åpnes på «Spørsmål 1 av 10». Han svarer og trykker «Neste» ti ganger. S10 viser at alle er besvart, og han trykker «Lever».
7. **Høydepunkt:** S11 viser «7 av 10 riktige» og «3 spørsmål er lagt i feilbanken». Tilbake på S7 er dekningsgraden 70 %, fordi bare middels er gjort, og nivåer som ikke er gjort, trekker ikke ned (FR-24). «Øv på feil (3)» er klar.

**Feil:** Han velger først `forelesning.mp4`. S6 viser «Formatet støttes ikke. Bruk PDF, DOCX, TXT, PPTX, JPG eller PNG.» ved filvelgeren (UJ-4).

### Flyt 2: Avbrutt og fortsatt på mobilen (Tore, mellom to forelesninger og senere på bussen). Realiserer UJ-3.

1. Tore starter en vanskelig quiz med 20 spørsmål på PC og svarer på 10.
2. Han må gå og lukker fanen.
3. På bussen åpner han FåreQuiz på mobilen og går til S3, så S4 og så S7. Quizkortet viser «Påbegynt – spørsmål 11 av 20» og «Fortsett».
4. **Høydepunkt:** S9 åpnes på spørsmål 11. De ti første svarene er der, og han kan bla tilbake og se dem.
5. Han svarer på resten, leverer og ser resultatet på S11.

### Flyt 3: Øv på feil til spørsmålene er lært (Tore, kvelden før eksamen, på mobilen). Realiserer UJ-2.

1. På S3 ser Tore at «Webutvikling» har 48 %. Han åpner notatet med flest spørsmål i feilbanken.
2. Han trykker «Øv på feil (5)». S12 viser de fem spørsmålene med alternativene i ny rekkefølge og uten fasit.
3. Han leverer: 4 riktige. To av spørsmålene hadde han også fått riktig forrige gang.
4. **Høydepunkt:** Resultatet viser «2 spørsmål er lært», og nå vises fasiten for akkurat de to. Feilbanken har 3 igjen, og dekningsgraden for notatet går opp.

### Flyt 4: Sensor i testmodus. Realiserer UJ-5.

1. Sensor følger README-en og åpner appen. Testmodus-banneret vises, og S1 viser testbrukerens e-post og passord.
2. Sensor logger inn og ser på S3 et ferdig emne med dekningsgrad.
3. Sensor laster opp et testdokument og lager en quiz. S8 viser de samme stegene, og quizen er merket «Laget av KI».
4. **Høydepunkt:** Sensor tar quizen, øver på feil og ser dekningsgraden endre seg. Alt skjer uten API-nøkkel.
