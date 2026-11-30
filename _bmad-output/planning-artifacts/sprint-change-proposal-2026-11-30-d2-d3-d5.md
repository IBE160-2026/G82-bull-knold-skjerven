---
title: 'Endringsforslag: øving for et emne (D2), ny dekningsgrad (D3) og navn på notater (D5)'
status: 'godkjent'
created: '2026-11-30'
author: 'Christian (med Claude)'
gjelder: 'PRD (FR-22–FR-25, ny FR-32, ordlisten og SM-3), epics (TF-6, kravoversikten og ny Epic 7) og sprint-status'
---

# Endringsforslag: øving for et emne, ny dekningsgrad og navn på notater

## 1. Hvorfor

Etter den manuelle testen tok gruppa tre beslutninger i møtet 29.11 som endrer kravene. De står i [test_feedback_samlet.md](../implementation-artifacts/manuell-test/test_feedback_samlet.md):

- **D2 (MAG-08):** «Øv på feil» kan startes for ett notat, som i dag, eller for et helt emne med feilene fra alle notatene. «Per quiz» (CHR-06) blir ikke laget.
- **D3 (MAG-12):** Dekningsgraden trekkes ikke ned av nivåer man ikke har gjort. I dag gir lett 0 %, middels 20 % og ingen quiz på vanskelig 6 %. Med den nye regelen blir det 12 %.
- **D5 (MAG-06):** Notater får et navn uten filendelse, og navnet kan endres som for emner.

Arkitekturen er allerede oppdatert samme kveld (`4c8c19c`): AD-1, AD-4, AD-6, AD-8, AD-12, AD-14 og AD-16 og URL-konvensjonen. Det som mangler, er PRD-en og epics. Ifølge D1 og D2 skal det være på plass før koden endres.

Alle tre beslutningene er tatt. Gruppa trenger bare å godkjenne at teksten under stemmer med det som ble avgjort.

## 2. Sjekklisten (bmad-correct-course)

| # | Punkt | Status | Funn |
|---|---|---|---|
| 1.1 | Utløser | [x] | Manuell test 26.–29.11, funnene MAG-06, MAG-08 og MAG-12, avgjort i D2, D3 og D5. |
| 1.2 | Problemtype | [x] | Nye krav fra brukerne (testen), ikke en teknisk begrensning. |
| 1.3 | Bevis | [x] | Funnene i personfilene og regneeksemplet i D3. |
| 2.1 | Epicene som berøres | [x] | Epic 1 (1.5 navn), Epic 4 (4.1 øving) og Epic 5 (5.1 og 5.2 dekningsgrad). Alle er ferdige eller i review og kan fortsatt fullføres. |
| 2.2 | Endringer på epic-nivå | [!] | Ny **Epic 7: Rettinger etter den manuelle testen**, med tre stories. De ferdige storyene endres ikke, så historikken bevares. |
| 2.3–2.4 | Andre epics | [x] | Epic 6 (seed og sluttkontroll) må kjøres på nytt etter Epic 7. Ingen epics blir overflødige. |
| 2.5 | Rekkefølge | [x] | 7.1 (dekningsgrad) først, fordi den er minst og ikke trenger migrering. Så 7.3 (navn) og 7.2 (emneøving). |
| 3.1 | PRD | [!] | FR-22, FR-23, FR-24 og FR-25 endres. Ny FR-32. Ordlisten og SM-3 justeres. Se kapittel 3. |
| 3.2 | Arkitektur | [x] | Allerede oppdatert 29.11 (`4c8c19c`). Ingen nye endringer. |
| 3.3 | UX | [!] | EXPERIENCE.md: S4 og S12 (emneøving), S7 (forklaringen av dekningsgraden), S4 og S7 (navn på notat). Ifølge D1 oppdateres EXPERIENCE.md og DESIGN.md samlet til slutt. Endringene er listet i kapittel 6. |
| 3.4 | Andre artefakter | [x] | `seed_testdata` (AD-21) må gi notatene navn. README nevner ikke dette. Ingen endringer i CI. |
| 4.1 | Direkte justering | Mulig | Middels innsats, lav risiko. Alt bygger på tjenester som finnes. |
| 4.2 | Rulle tilbake | Ikke mulig | Ingenting blir enklere av å rulle tilbake. |
| 4.3 | Redusere MVP | Ikke nødvendig | Fristen er 15.12. Epic 7 kan kuttes i rekkefølgen 7.2 → 7.3 hvis tiden blir knapp. |

## 3. Tekst til PRD-en

### § 4.6, FR-22 (erstatter dagens tekst)

> #### FR-22: Øv på feil
> En bruker kan starte «Øv på feil» for et notat eller for et emne. For et notat får hen spørsmålene i notatets feilbank. For et emne får hen spørsmålene i feilbankene til alle notatene i emnet. Alternativene står i ny rekkefølge og uten fasit. Realiserer UJ-2.
> - Alternativene stokkes på nytt for hver økt.
> - Er feilbanken tom (for et emne: alle notatenes feilbanker), er knappen låst og viser at det ikke er noe å øve på.
> - Tallet på knappen er antall spørsmål økten får.
> - Brukeren kan ha én påbegynt øving per notat og én per emne samtidig.
> - Brukeren svarer på alle spørsmålene i økten og leverer. Svarene lagres underveis på samme måte som i et forsøk (FR-18).
> - Økten vises ikke i historikken.
> - *(Endret 30.11.2026: øving for et emne, gruppemøtet 29.11, D2.)*

### § 4.6, FR-23 (siste punkt erstattes)

> - Svar i «Øv på feil», enten den gjelder notatet eller emnet, og i nye forsøk på den opprinnelige quizen teller alle.

### § 4.7, FR-24 (punktene erstattes)

> #### FR-24: Dekningsgrad per notat
> Appen viser dekningsgraden for hvert notat. Realiserer UJ-2.
> - For hver vanskelighetsgrad regnes andelen dekkede spørsmål av alle spørsmålene på det nivået i notatets quizer.
> - Et nivå teller med når brukeren har levert minst én quiz eller øving med svar på nivået. Nivåer som ikke er gjort, trekker ikke ned.
> - Dekningsgraden er det vektede snittet av nivåene som teller, med vektene 20 % for lett, 30 % for middels og 50 % for vanskelig, delt på summen av vektene som teller.
> - Lett 0 %, middels 20 % og vanskelig ikke gjort gir (0,2 × 0 % + 0,3 × 20 %) / 0,5 = 12 %.
> - Lett 100 %, middels 50 % og vanskelig ikke gjort gir (0,2 × 100 % + 0,3 × 50 %) / 0,5 = 70 %.
> - Har brukeren bare gjort lett og har alt riktig, er dekningsgraden 100 %.
> - Lager brukeren en ny quiz på et nivå som allerede er gjort, kan dekningsgraden gå ned, fordi de nye spørsmålene ikke er besvart ennå. En ny quiz på et nivå som ikke er gjort, endrer ingenting før den er levert.
> - Har ingen nivåer blitt gjort, har notatet ingen dekningsgrad.
> - Spørsmål som ennå ikke er besvart i et levert forsøk, er ikke dekket.
> - Meldte spørsmål telles ikke (FR-31).
> - *(Endret 30.11.2026: nivåer som ikke er gjort, trekker ikke ned, gruppemøtet 29.11, D3. Dette erstatter faglærerens forslag om at dekningsgraden ikke kan bli over 50 % uten quiz på vanskelig, § 4.5 i tilbakemeldingen. Faglæreren skrev at det er greit så lenge det er bevisst.)*

### § 4.7, FR-25 (punktene erstattes)

> - To notater med 80 % og 40 % gir 60 % for emnet.
> - Notater uten dekningsgrad (ingen gjorte nivåer) telles ikke med i snittet.
> - Et emne uten notater, eller der ingen notater har en dekningsgrad, viser ingen dekningsgrad.

### § 4.2, ny FR-32 (etter FR-6)

> #### FR-32: Gi notat nytt navn
> En bruker kan gi et notat nytt navn. Realiserer UJ-2.
> - Når notatet lastes opp, får det navnet på filen uten filendelse.
> - Navnet kan ikke være tomt, men det trenger ikke være unikt.
> - Det opprinnelige filnavnet beholdes.
> - Quizer, feilbank og historikk påvirkes ikke.
> - Prioritet: bør. *(Lagt til 30.11.2026, gruppemøtet 29.11, D5.)*

### Ordlisten og SM-3

- **Feilbank:** «… Én feilbank per notat. «Øv på feil» for et emne bruker feilbankene til alle notatene i emnet.»
- **Notat:** «En opplastet fil og alt som hører til den. Har et navn som kan endres (FR-32). Hører til ett emne. Har mange quizer og én feilbank.»
- **SM-3:** «… blant annet feilbank, to riktige på rad, nullstilling og regneeksemplene i FR-24.» (i stedet for «regneeksempelet på 35 %»)

## 4. Arkitekturen

Ingen nye endringer. ARCHITECTURE-SPINE.md ble oppdatert 29.11 (`4c8c19c`) og stemmer med teksten over:

- **AD-4:** gjorte nivåer og snittet for emnet.
- **AD-6 og AD-8:** `Okt.emne` er alltid satt og er eierstien. `Okt.notat` er tom bare ved øving for et emne.
- **AD-16:** `apne_rader(omfang)` gir både telleren og innholdet i en ny økt.
- **AD-1 og AD-14:** `Notat.navn` og `services.notater.gi_nytt_navn`.
- **URL-er:** `/emner/<id>/ov/` og `/notater/<id>/navn/`.

Når kapittel 3 er limt inn, kan setningen «FR-21–FR-25 i PRD-en må oppdateres tilsvarende» i spine-en strykes.

## 5. Epics og stories (epics-christian.md)

**Kravoversikten:** FR-24 og FR-25 får den nye teksten. FR-22 nevner emnet. FR-32 legges til. Prioriteringstabellen: FR-32 under «bør», og «FR-22 (øving for et emne)» under «kan kuttes først».

**TF-6:** «**Endret 30.11 (D3):** Første del gjelder fortsatt for nivåer som er gjort. Andre del (over 50 % uten vanskelig) gjelder ikke lenger, fordi nivåer som ikke er gjort, ikke trekker ned. Faglæreren godtok begge deler så lenge det er bevisst.»

**Story 5.1 og 5.2:** En merknad øverst: «Regelen for nivåer uten quiz er endret i story 7.1.» Akseptansekriteriene i de ferdige storyene endres ikke.

### Ny Epic 7: Rettinger etter den manuelle testen

Studenten får de endringene gruppa avgjorde etter den manuelle testen 26.–29.11: en dekningsgrad som bare måler det man har gjort, øving for et helt emne og notater med eget navn. Resten av funnene i test_feedback_samlet.md rettes som feil eller utseende etter D1 og trenger ingen stories.

#### Story 7.1: Dekningsgrad over gjorte nivåer

Som student,
vil jeg at dekningsgraden bare måler nivåene jeg har gjort,
slik at den ikke virker lav bare fordi jeg ikke har begynt på vanskelig ennå.

*Prioritet: bør. FR-24, FR-25, AD-4. D3, MAG-12.*

**Gitt** `services.dekningsgrad`
**Når** dekningsgraden for et notat regnes ut
**Så** teller et nivå bare når minst ett spørsmål på nivået, som ikke er meldt, har et `Svar` i en levert `Okt` (forsøk eller øving)
**Og** dekningsgraden er summen av vekt × andel for nivåene som teller, delt på summen av vektene deres
**Og** et notat uten gjorte nivåer har ingen dekningsgrad (`None`), også når det har quizer

**Gitt** testene
**Når** de kjøres
**Så** gir lett 0 %, middels 20 % og vanskelig ikke gjort nøyaktig 12 %
**Og** lett 100 %, middels 50 % og vanskelig ikke gjort gir 70 %
**Og** bare lett med alt riktig gir 100 %
**Og** en ny quiz på et gjort nivå senker dekningsgraden, mens en ny quiz på et nivå som ikke er gjort, ikke endrer den
**Og** snittet for emnet hopper over notater uten dekningsgrad

**Gitt** Notatsiden (S7), Emnesiden (S4) og Oversikt (S3)
**Når** de vises
**Så** viser et nivå som ikke er gjort, «Ikke tatt ennå» i stedet for 0 %, og notatet viser «Ingen dekningsgrad» når ingen nivåer er gjort
**Og** hjelpeteksten på S7 sier at bare nivåene du har tatt teller, og at en ny quiz på et nivå du har tatt, kan senke dekningsgraden. Setningen «Uten quiz på vanskelig kommer du ikke over 50 %» fjernes

#### Story 7.2: Øve på feil for et helt emne

Som student,
vil jeg øve på feilene fra alle notatene i et emne i én økt,
slik at jeg kan repetere hele emnet før eksamen.

*Prioritet: kan kuttes først. FR-22, FR-23, AD-6, AD-8, AD-16. D2, MAG-08, D4 (C).*

**Gitt** modellen `Okt`
**Når** migreringen kjøres
**Så** har `Okt` feltet `emne` (alltid satt, fylt fra `notat.emne` for eksisterende økter), og `notat` kan være tom bare når `type=oving`
**Og** de betingede `UniqueConstraint`-ene gir høyst én påbegynt øving per notat og høyst én per emne med tom `notat` (AD-6)
**Og** eierstien for `Okt` er `emne__eier` i `studier/tilgang.py` (AD-8)

**Gitt** Emnesiden (S4) med N spørsmål i feilbankene til notatene
**Når** siden vises
**Så** står knappen «Øv på feil (N)» for emnet, låst med «Ingen spørsmål i feilbanken» når N er 0 og ingen øving for emnet er påbegynt, og «Fortsett» når en er påbegynt
**Og** N er `apne_rader(emne).count()`, den samme kilden som innholdet i en ny økt (AD-16)

**Gitt** «Øv på feil» for emnet (POST til `/emner/<id>/ov/`)
**Når** økten startes
**Så** inneholder `Okt.innhold` de åpne feilbankradene fra alle notatene i emnet, uten meldte spørsmål, sortert på når raden ble opprettet
**Og** brødsmulene, «Tilbake til emnet», sidetittelen og kortet under «Fortsett der du slapp» bruker emnet, ikke notatet
**Og** en påbegynt øving for et notat påvirker ikke knappen for emnet, og omvendt

**Gitt** resultatsiden etter en øving for emnet
**Når** den vises
**Så** gjelder «Øv på feil (N)» emnet, og lenken tilbake går til emnet (D4, C)

**Gitt** et emne som tilhører en annen bruker
**Når** noen starter eller åpner en øving for det
**Så** får hen «Fant ikke siden»

#### Story 7.3: Gi notat nytt navn

Som student,
vil jeg at notatet har et ryddig navn som jeg kan endre,
slik at lista over notater er lett å lese.

*Prioritet: bør. FR-32, AD-1, AD-14. D5, MAG-06, MAG-03, CHR-05.*

**Gitt** modellen `Notat`
**Når** migreringen kjøres
**Så** har `Notat` feltet `navn`, fylt med `originalnavn` uten endelse for eksisterende notater, og `originalnavn` endres aldri
**Og** `last_opp` setter `navn` til filnavnet uten endelse

**Gitt** Notatsiden (S7)
**Når** brukeren trykker «Gi nytt navn», som står som en liten lenke nederst på siden med samme mønster som på S4, og lagrer
**Så** lagrer `services.notater.gi_nytt_navn(notat, navn)` navnet med samme rensing og lengde som for emner, via POST til `/notater/<id>/navn/`
**Og** et tomt navn gir «Navnet kan ikke være tomt.» ved feltet, med fokus dit
**Og** to notater kan ha samme navn

**Gitt** alle sider som viser et notat
**Når** de vises
**Så** brukes `navn` i notatkort, brødsmuler, sidetitler, «Fortsett der du slapp» og resultatsider, aldri `originalnavn`
**Og** `seed_testdata` gir notatene navn gjennom `last_opp` (AD-21)

**Gitt** et notat som tilhører en annen bruker
**Når** noen poster et nytt navn
**Så** får hen «Fant ikke siden»

### Sprint-status

```yaml
  epic-7: backlog
  7-1-dekningsgrad-over-gjorte-nivaer: backlog
  7-2-ove-pa-feil-for-et-helt-emne: backlog
  7-3-gi-notat-nytt-navn: backlog
  epic-7-retrospective: optional
```

## 6. UX (EXPERIENCE.md, samlet til slutt etter D1)

- **S4:** knappen «Øv på feil (N)» for emnet. Navn på notatet i stedet for filnavn.
- **S7:** forklaringen av dekningsgraden og «Ikke tatt ennå» for nivåer som ikke er gjort. «Gi nytt navn» for notatet.
- **S12:** tittel, brødsmuler og «Tilbake til emnet» ved øving for et emne.
- **«Valgt bort»:** «Øv på feil»-kort på S3 er fortsatt valgt bort. Øving for et emne startes fra S4.

## 7. Hva det betyr for koden

| Story | Filer | Migrering |
|---|---|---|
| 7.1 | `studier/services/dekningsgrad.py`, `templates/studier/notat.html` (forklaringen og nivåene), testene for dekningsgraden | Nei |
| 7.2 | `studier/models.py` (`Okt.emne`, `notat` nullbar, constraints), `studier/services/okter.py` og `feilbank.py` (`apne_rader(omfang)`, `start_eller_fortsett_okt(emne)`), `studier/tilgang.py`, `studier/views.py` og `urls.py`, `templates/studier/emne.html`, `resultat.html`, `_ov_pa_feil.html`, `farequiz/views.py` (fortsett-radene) | Ja, med datamigrering for `Okt.emne` |
| 7.3 | `studier/models.py` (`Notat.navn`), `studier/services/notater.py`, `studier/views.py` og `urls.py`, malene som viser notatnavn, `seed_testdata` | Ja, med datamigrering for `Notat.navn` |

Omfanget er **moderat**: tre nye stories i en ny epic, men ingen nye arkitekturvalg. Utvikleren bygger dem med `bmad-build`, én om gangen.

## 8. Godkjenning

Godkjent av Christian 30.11.2026, på grunnlag av beslutningene D2, D3 og D5 som gruppa (Christian, Martin og Magnus) tok i møtet 29.11. Kapittel 3 er lagt inn i PRD-en og kapittel 5 i epics-christian.md og sprint-status.yaml samme dag. Visningen «Ikke tatt ennå» for nivåer som ikke er gjort (story 7.1), er Claudes forslag og kan endres når storyen bygges.

## 9. Neste steg

1. ~~Forslaget godkjennes.~~ Gjort 30.11.
2. ~~Kapittel 3 limes inn i PRD-en og kapittel 5 i epics og sprint-status.~~ Gjort 30.11.
3. Storyene bygges med `bmad-build` i rekkefølgen 7.1, 7.3 og 7.2.
