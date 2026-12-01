# Retting av samlet feedback

## 2026-11-30 kl. 13:02 — crbull

### Oppgave
Begynne å rette funnene i den felles fila [test_feedback_samlet.md](../../_bmad-output/implementation-artifacts/manuell-test/test_feedback_samlet.md), slik gruppa avgjorde i møtet 29.11. Ifølge D1 rettes ett funn om gangen, og forslagene i funnene følges.

### Plan
- Begynne med de enkle funnene på S3 og S4, som ikke krever endringer i PRD eller arkitektur: CHR-01, CHR-02, CHR-04 og MAG-03/CHR-05.
- D2 (emneøving) og D3 (dekningsgrad) må gjennom `bmad-correct-course` før koden endres. Funksjonsfeil (for eksempel MAG-09) rettes med `bmad-build`.
- Bare CSS-klasser som allerede finnes i `app.css` er brukt, fordi Tailwind-CLI-en ikke er installert på maskinen.

### Resultat
- Commit `36360cd`:
  - S3: emnene først, «Fortsett der du slapp» under dem. Det siste forsøket vises direkte, og resten ligger i `<details>` («Vis N påbegynte til»). Raden er flyttet til `templates/studier/_fortsett_rad.html`.
  - S4: «Spørsmål i feilbanken» i flisen og på notatkortene, h2 «Notater og quizer», og «Gi nytt navn» som en liten lenke nederst sammen med «Slett emne». Ordet «Gi nytt navn» er beholdt (D5 lot det være åpent).
  - Testene er oppdatert, med nye tester for rekkefølgen på S3 og S4. Hele suiten: 593 tester OK.
- Commit `d2a8a13`: status satt til rettet i den samlede fila, i Christians fil og for MAG-03 i Magnus' fil.
- Begge commitene er pushet til `main`.
- Tailwind v4.3.5 CLI lastet ned til `C:/Users/chbul/tools/tailwind/tailwindcss.exe` (sjekksum kontrollert). Bygget gir samme `app.css` som i repoet. `TAILWIND_BIN` er ikke satt permanent, så stien må gis med i kommandoen.
- `bmad-correct-course` for D2, D3 og D5: [sprint-change-proposal-2026-11-30-d2-d3-d5.md](../../_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-30-d2-d3-d5.md), godkjent av Christian. PRD-en (FR-22–FR-25, ny FR-32), epics (ny Epic 7 med 7.1–7.3) og sprint-status er oppdatert i `0fd762d`. Arkitekturen var oppdatert 29.11.
- MAG-09 kunne ikke gjenskapes. Regresjonstest i `5837c0c`, status «åpent punkt».
- D4 A og B og D6.4 i `02d9129`: «Se over og lever» som knapp på S9, lenker og ramme for ubesvarte på S10, «Fortsett» til S10 når alt er besvart (`forste_ubesvarte` gir `None`), «spørsmål N av M» viser spørsmålet man fortsetter på, og knappene på S11/S12 i rekkefølgen fra D4 med ny «Avslutt». 597 tester OK. Statusene er oppdatert i `a1fdfcb`.
- Story 7.1 (dekningsgrad over gjorte nivåer) med `bmad-build`, rute oneshot: [spec-7-1](../../_bmad-output/implementation-artifacts/spec-7-1-dekningsgrad-over-gjorte-nivaer.md) og ny `epic-7-context.md`. Commit `d01d9c0`, 602 tester OK. Sprint-status: 7.1 i `review`. Review gjort her i økta, ikke med Blind Hunter-underagent.
- Story 7.3 (gi notat nytt navn) med `bmad-build`, rute dispatch, spec godkjent av Christian: [spec-7-3](../../_bmad-output/implementation-artifacts/spec-7-3-gi-notat-nytt-navn.md). `Notat.navn` og migreringen `0002_notat_navn` (med datamigrering), `gi_nytt_navn`, `/notater/<id>/navn/` og «Gi nytt navn» nederst på S7. Commit `a5d0d70`, 615 tester OK. Migreringen og `seed_testdata` er kjørt lokalt. Sprint-status: 7.3 i `review`.
- Story 7.2 (øve på feil for et helt emne) med `bmad-build`, rute dispatch, spec godkjent av Christian: [spec-7-2](../../_bmad-output/implementation-artifacts/spec-7-2-ove-pa-feil-for-et-helt-emne.md). `Okt.emne` og nullbar `notat` (migrering `0003_okt_emne`), omfang i `apne_rader` og `start_eller_fortsett_okt`, `/emner/<id>/ov/`, knappen på S4 og «Tilbake til emnet» på S12 (D4 C). Commit `f028d1e`, 629 tester OK. Migreringen og seed er kjørt lokalt. Sprint-status: 7.2 i `review`. Axe-testene i nettleseren er ført i `deferred-work.md`.
- Christian testet Epic 7 i nettleseren, og funnene er rettet og ført som SAM-02 til SAM-08 i den samlede fila: «Se over og lever» bare på siste spørsmål (`4a9e136`), brune bokser for valgene etter resultatet (`80c60c2`), «Slett emne» og «Endre emnenavn»/«Endre notatnavn» som bokser (`0e029e1`), hvit «Last opp» over KI-meldingen (`84ab622`), sauen i flisen for emnets dekningsgrad (`67dceee`), «Logg ut» som «Tilbake» og «Meny» (`115bc7f`), og «Notater og quizer» over «Øv på feil» (`890c74a`).
- Fra den samlede fila: SAM-01 sauen på alle stolper (`0f59a92`), MAG-10 ventesiden med reiseruten og fåret som svever (`617761e`), og MAG-04/MAG-05 norsk «Velg fil» og feilen som forsvinner (`e5fc0b2`).
- UU-funnene i `a04bed1`: `static/js/fokus.js` flytter fokus til `[autofocus]` (MAR-07, og MAR-06 der poengsummen får fokus), KI-merket får fokus først og svaralternativene er en radiogroup med spørsmålet som navn (MAR-08, MAR-04), og toppfeltet og menyen holder seg innenfor skjermen ved 320 px og 200 % (MAR-09/10). Chromium for Playwright er installert, og axe-testene er kjørt: 45 OK, med nye sjekker av fokus og menyens plassering. Vanlige tester: 631 OK.
- Resten av den samlede fila: SAM-09 hvit «Vis N påbegynte til» (`a089578`), D6.3 feilfargen `#963D1C` også for øvemodus, i CSS og DESIGN.md (`44c560e`), MAR-05 10 s i testmodus via `TESTMODUS_FORSINKELSE` (`a9c27bd`), og MAG-11/MAG-02 mindre luft på S9 og et halvgjennomsiktig felt bak innholdskolonnen (`89aeef7`). Målt med Playwright: «Neste» har 75 px klaring på 1366×657 og 150 px på 390×844. 635 tester og 45 axe-tester OK.
- Alle funnene i test_feedback_samlet.md er nå rettet eller avvist, bortsett fra MAG-09 (kunne ikke gjenskapes).

### Åpne punkter
- S3 og S4 må sjekkes visuelt i nettleseren (360 px, tastatur).
- Epic 7 er bygget (7.1, 7.2 og 7.3 i `review`). Alt må sjekkes i nettleser: dekningsgraden på S3/S4/S7, «Gi nytt navn» på S7 og «Øv på feil» for emnet på S4 og S12.
- UU-rettingene (MAR-04, MAR-06, MAR-07, MAR-08) må sjekkes med VoiceOver på Mac (Martin). Fokus er sjekket i Chromium, men ikke opplesningen.
- Neste etter D1: løkka som forbedrer design og informasjonsvisning innenfor faste rammer for UU og kontrast, og til slutt oppdatering av DESIGN.md og EXPERIENCE.md, så de stemmer med appen (SAM-01–SAM-09, D2–D6, Epic 7).
- MAR-05 bør sjekkes med VoiceOver (punkt 5 i sluttkontrollen).
- Alle i gruppa må kjøre `uv run python manage.py migrate` etter pull, fordi 7.3 og 7.2 har nye migreringer (0002 og 0003).
- Resten av den samlede fila er åpen: UU-funnene (MAR-04, MAR-06, MAR-07, MAR-08, MAR-09/10), MAG-02, MAG-04, MAG-05, MAG-10, MAG-11, MAR-05 (forsinkelse i testmodus), D6.3 (feilfarge) og SAM-01.
- MAG-09: Magnus prøver å gjenskape og noterer stegene.

## 2026-12-01 kl. 12:31 — crbull

### Oppgave
Starte designløkka fra D1: forbedre design og informasjonsvisning skjermgruppe for skjermgruppe innenfor faste rammer for UU og kontrast, og la Christian godkjenne forslagene for hver gruppe før de gjøres. Til slutt skal DESIGN.md og EXPERIENCE.md oppdateres.

### Plan
- Løkka følger forslaget i Magnus' logg [designlokke-og-pr-18](../magnusgjerstad/976-2026-11-29-19-36-27-designlokke-og-pr-18.md): bilder i fire størrelser, poeng 1–5 på seks punkter, endring, tester og nye bilder. Stopp ved minst 4 på alt eller etter 5 runder.
- Bildene tas med testdata i en egen testdatabase, så Christians egne emner ikke påvirkes.
- Christian valgte å godkjenne forslagene per gruppe.

### Resultat
- 30.11: SAM-10 (én boks for «Fortsett der du slapp»), SAM-11 (strek under overskrifter og emnenavn) og bakgrunnen tilbake (MAG-02 avvist) i `cdb9aea`.
- 30.11: bildeverktøyet `farequiz/tests_designbilder.py` (`599baa7`). Det arver tilstandene fra `tests_axe.py`. Runde 1: 45 tilstander i fire størrelser, ingen sider ruller sidelengs.
- Gruppe 1 (S1, S2, S1b, S15) i `d555c01`. S2, S1b og S15 hadde aldri fått stil (ingen klasser siden story 1.2, usynlige felt på S2). De har nå kort, synlige felt, knapper og ordentlig tekst (ny klasse `.tekst`). Poeng fra snitt 2,0–2,2 til 4,0–4,7. Designlogg og bilder før og etter: [designlogg.md](../../_bmad-output/implementation-artifacts/designlokke/designlogg.md). 635 tester og 45 axe-tester OK.

### Åpne punkter
- Designløkka: gruppe 2 (S3, S4, S13, S16), gruppe 3 (S5–S8), gruppe 4 (S9–S12, meld) og gruppe 5 (toppfelt, meny, S14) gjenstår. Deretter DESIGN.md og EXPERIENCE.md, med avviket for S1b (vanlig side, ikke modal).
- Personvernerklæringen har kontaktperson «Ola Normann, ola@normann.no» (plassholder). Gruppa må si hvem det skal være før levering.


## 2026-12-01 kl. 15:40 — crbull

### Oppgave
Fullføre designløkka (gruppe 2–5) og oppdatere DESIGN.md og EXPERIENCE.md. Christian ville se endringene i appen før de ble lagt inn i `main`.

### Plan
- Hver gruppe: bilder, poeng og forslag. Christian velger forslag, og endringene lages på en egen gren (`designlokke-gruppeN`) som bare committes lokalt.
- Christian ser på grenen i appen og på bilder før og etter side om side. Ved «behold» blir grenen spolt fram inn i `main` og pushet, og grenen slettes.

### Resultat
- Gruppe 2 (S3, S4, S13, S16) i `212ce4b`: kort på «Nytt emne» og «Slett emne» (rød kant), tomme tilstander i lyse kort. Logg i `282f82a`.
- Gruppe 3 (S5–S8) i `dddae7a`: «Lag ny quiz» i et kort (ny mal `_ny_quiz.html`) og øverst uten quiz, slik EXPERIENCE.md krever, opplastingen i et kort og hvit «Tilbake til notatet» på S8. Logg i `5fe582a`.
- Gruppe 4 (S9–S12, meld) i `1d9b532`: poengsum og hvert svar i egne kort på S11/S12 (rød kant på feil, grønn på lært), like bokser i to kolonner på S10 og advarselskort på «Meld som feil». Logg i `3deec71`.
- Gruppe 5 (toppfelt, meny, S14) i `4d643b4`: S14 i kort med tekst og knapp, og menyen markerer siden man står på (`aria-current`). Nye tester i `test_meny.py`.
- DESIGN.md og EXPERIENCE.md oppdatert i `22bba97`: skjemakort, tomt kort, advarselskort, svarkort, menymarkering, `.tekst`, S1b som vanlig side, S14 og tilstandene på S3/S4/S7/S10/S11.
- Alle sidene har minst 4 av 5 på alle punktene. 638 tester og 45 axe-tester OK, og ingen sider ruller sidelengs ved 320 px eller 200 %. Alt står i [designlogg.md](../../_bmad-output/implementation-artifacts/designlokke/designlogg.md).

### Åpne punkter
- Martin bør sjekke de nye kortene (S10, S11/S12, meld, menyen) med VoiceOver sammen med MAR-04 til MAR-08.
- Kontaktpersonen i personvernerklæringen («Ola Normann») må byttes før levering.

## 2026-12-01 kl. 15:30 — crbull

### Oppgave
Story 6.4: kjøre målingen av KI-kvalitet og genereringstid mot ekte modell med nøkkelen fra Magnus, og fylle ut `ki-kvalitet-6-4.md`.

### Plan
- `maal_ki_kvalitet` kjøres med `TESTMODUS=0` bare for kommandoen. `.env` endres ikke, og serveren står i testmodus.
- Christian valgte rettingen av feilen med 30 spørsmål og at Claude lager et utkast til SM-2-vurderingen.

### Resultat
- Første kjøring (`PROMPT_VERSJON` 1): 15 av 15 quizer med 10 spørsmål besto, med riktig språk. Alle tre tidskallene med 30 spørsmål feilet med `format` (28–29 av 30). En prøve med 20 ga 19 i to av tre kall. Det betyr at maks 20 ikke ville løst det, og Christian valgte da å be om flere og kutte.
- Retting i `93128d0`: modellen bes om 2–4 ekstra spørsmål (`ekstra`), og svaret kuttes til valgt antall. `PROMPT_VERSJON` er 2, med nytt fingeravtrykk og nye tester. Mock-svarene er laget på nytt, og alle 15 med 30 spørsmål besto på første forsøk. 641 tester og 45 axe-tester OK.
- Andre kjøring: alle 18 kallene besto, med 57 s typisk for 30 spørsmål. Claudes utkast til SM-2: 149 av 150 gode (99,3 %). Det ene er tvetydig (relativ sti på html/vanskelig nr. 6).
- `ki-kvalitet-6-4.md`, begge rapportene og sprint-status i `2457083`.

### Åpne punkter
- Christian eller gruppa bekrefter SM-2-utkastet i rapporten for versjon 2. Deretter kan 6.4 settes til `done`.
- `seed_testdata` og testen med ny klone (6.2) bør kjøres igjen etter de nye mock-svarene.
