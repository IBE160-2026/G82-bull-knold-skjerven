# Epic 7 Context: Rettinger etter den manuelle testen

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->
<!-- Kompilert 30.11.2026, etter endringsforslaget for D2, D3 og D5 (0fd762d). Epic 1–6 er bygget. -->

## Goal

Studenten får endringene gruppa avgjorde etter den manuelle testen 26.–29.11. Dekningsgraden skal bare måle det studenten har gjort, slik at den ikke virker lav fordi vanskelig ikke er påbegynt. «Øv på feil» kan startes for et helt emne, ikke bare for ett notat. Notater får et lesbart navn uten filendelse som kan endres. Alle tre bygger på tjenester og sider som finnes. Ingen nye arkitekturvalg trengs, fordi arkitekturen ble oppdatert 29.11. Prioritet: 7.1 og 7.3 er «bør», og 7.2 kan kuttes først.

## Stories

- Story 7.1: Dekningsgrad over gjorte nivåer
- Story 7.2: Øve på feil for et helt emne
- Story 7.3: Gi notat nytt navn

## Requirements & Constraints

- **Gjort nivå:** et nivå teller når minst ett spørsmål på nivået, som ikke er meldt, har et svar i en levert økt (forsøk eller øving). Nivåer som ikke er gjort, trekker ikke ned.
- **Dekningsgrad per notat:** summen av vekt × andel for de gjorte nivåene, delt på summen av vektene deres (lett 0,2, middels 0,3, vanskelig 0,5). Innenfor et gjort nivå er nevneren fortsatt alle ikke-meldte spørsmål i notatets quizer på nivået, så en ny quiz på et gjort nivå kan senke tallet. Uten gjorte nivåer har notatet ingen dekningsgrad.
- **Testtilfeller:** lett 0 %, middels 20 %, vanskelig ikke gjort gir 12 %. Lett 100 %, middels 50 %, vanskelig ikke gjort gir 70 %. Bare lett med alt riktig gir 100 %.
- **Dekningsgrad per emne:** snittet av notatene som har en dekningsgrad. Emne uten notater, eller uten notater med dekningsgrad, har ingen dekningsgrad.
- **Øving for et emne:** spørsmålene i feilbankene til alle notatene i emnet. Én påbegynt øving per notat og én per emne kan finnes samtidig. Tallet på knappen er antall spørsmål økten får. Knappen er låst bare når det ikke er noe å øve på og ingen øving med samme omfang er påbegynt.
- **Navn på notat:** filnavnet uten endelse ved opplasting. Kan ikke være tomt, trenger ikke være unikt. Originalnavnet beholdes. Quizer, feilbank og historikk påvirkes ikke.
- **Universell utforming (WCAG 2.2 A/AA)** og 360 px uten vannrett rulling gjelder alle endrede sider.

## Technical Decisions

- **AD-4:** `studier/services/dekningsgrad.py` er eneste implementasjon. Den gir tall mellom 0 og 1 uten avrunding, eller `None`, og lagrer aldri noe. Avrunding skjer bare i malen (`hel_prosent`). Meldte spørsmål filtreres med `Sporsmal.objects.ikke_meldt()`, den samme hjelperen som feilbanken bruker.
- **AD-6 og AD-8 (7.2):** `Okt.emne` er alltid satt og er eierstien (`emne__eier`). `Okt.notat` er tom bare ved øving for et emne. `CheckConstraint`: `quiz` satt ⇔ `type=forsok`, og `notat` tom ⇒ `type=oving`. Tre betingede `UniqueConstraint` for påbegynte økter. Kode som trenger det en økt hører til, bruker omfanget (notat eller emne), aldri `okt.notat` direkte.
- **AD-16 (7.2):** `apne_rader(omfang)` gir både telleren og innholdet i en ny økt. Knappen på resultatsiden har samme omfang som økten som ble levert.
- **AD-1 og AD-14 (7.3):** `Notat.navn` settes av `last_opp` og endres bare med `services.notater.gi_nytt_navn(notat, navn)`, med samme rensing og lengde som for emner. `originalnavn` endres aldri. Maler og sidetitler viser alltid `navn`.
- **URL-er:** `/emner/<id>/ov/` (øving for emnet) og `/notater/<id>/navn/` (nytt navn), begge POST.
- **Migreringer:** 7.2 og 7.3 trenger hver sin migrering med datamigrering (`Okt.emne` fra `notat.emne`, og `Notat.navn` fra `originalnavn` uten endelse). 7.1 trenger ingen.
- **CSS:** nye Tailwind-klasser krever at `static/css/app.css` bygges på nytt med `TAILWIND_BIN=/c/Users/chbul/tools/tailwind/tailwindcss.exe sh scripts/bygg-css.sh`.

## UX & Interaction Patterns

- **S7:** et nivå som ikke er gjort, vises som «Ikke tatt ennå» i stedet for 0 %. Hjelpeteksten sier at bare nivåene du har tatt teller, og at en ny quiz på et nivå du har tatt, kan senke dekningsgraden. Setningen om at du ikke kommer over 50 % uten vanskelig fjernes.
- **S3 og S4:** «Ingen dekningsgrad» når ingenting er gjort.
- **S4 (7.2):** knappen «Øv på feil (N)» for emnet, med samme mønster som på S7 («Fortsett» når påbegynt, låst med «Ingen spørsmål i feilbanken»).
- **S12 etter øving for et emne:** brødsmuler, sidetittel og «Tilbake til emnet» peker på emnet. Ellers er knappene som på S11 (D4).
- **«Gi nytt navn» for notat (7.3):** en liten lenke nederst på S7 med `<details>`, som for emnet på S4.

## Cross-Story Dependencies

- Byggerekkefølge: 7.1, så 7.3, så 7.2. 7.1 og 7.3 er uavhengige. 7.2 bør bygges sist, fordi den endrer `Okt` og alle steder som leser `okt.notat`.
- `seed_testdata` og testene for Epic 6 (sluttkontroll og axe) må kjøres på nytt etter epicen.
