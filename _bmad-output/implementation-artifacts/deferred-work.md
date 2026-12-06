# Utsatt arbeid

## Status 2.12.2026

Alle punktene er sjekket mot koden på `main` (`d74d358`). Hvert punkt har `resolved:` (løst, med kode og test) eller `status:` (hva som gjenstår og hvorfor).

| Status | Antall | Punkter |
|---|---|---|
| Løst | 13 | Lenkene i personvernerklæringen, `max_tokens`, mock-vakten, axe etter epic 7, fil uten rad ved sletting (1.6), leverte økter i flyten (3.1), kildesjekken for `registrer_svar` (3.2), «Ta på nytt» for øving og «Fortsett» på S11 (3.4), sekundærknappene (3.4), JavaScript-flytene på S6 (2.3) og S8 (2.5), som er dekket av axe-testen i nettleser, og uv-versjonen i CI (6.2) |
| Gruppa bestemmer | 2 | Løftene i personvernerklæringen og «brukervilkår» uten egen side (1.2) |
| Kjent begrensning | 4 | `--parallel` og testmodus (1.1), Tailwind-binæren (1.6), S16 uten filer (UX-DR34), tellingen «lagt i feilbanken» etter `nullstilt` (3.3) |
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-prosjektskjelett-med-datamodell-og-ci.md`
  summary: Ingen test eller CI-steg sjekker at testmodus tvinges på i arbeidsprosessene når testene kjøres med `--parallel`.
  evidence: Django 5.2 kaller `process_setup` bare med spawn (standard på Windows). CI kjører testene serielt, så fjernes `TestmodusParallelSuite.process_setup`, blir CI fortsatt grønn. Et parallelt CI-steg krever eksplisitt spawn-oppsett, fordi Python 3.14 på Linux bruker forkserver som standard.
  status: kjent begrensning (2.12). CI og README kjører testene serielt, så det har ingen følger for sensor eller gruppa.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-registrere-konto-logge-inn-og-godta-vilkarene.md`
  summary: Personvernerklæringen (S15) lover ting v1 ikke gjør: sletting av brukerkonto, varsel per e-post og at feilmeldinger slettes automatisk etter 30 dager.
  evidence: v1 har ingen kontosletting og ingen e-postutsending, og logging går bare til konsollen. Teksten er Martins fra prototypen og ble tatt inn uendret etter beslutningen 23.11. Martin eller gruppa må bestemme om teksten eller funksjonene skal endres.
  status: gruppa bestemmer (2.12), sammen med kontaktpersonen («Ola Normann») i samme tekst. Det minste som holder, er å omformulere de tre løftene så de stemmer med v1, for eksempel at du ber om sletting av kontoen på e-post.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-registrere-konto-logge-inn-og-godta-vilkarene.md`
  summary: Tre lenker i §4.1 i personvernerklæringen går til forsider (`claude.com`, `anthropic.com`), ikke til dokumentene de nevner (Privacy Center, veiledning om DPA og SCC, Trust Center).
  evidence: Plassholderlenker fra prototypen. De riktige adressene må slås opp og legges inn.
  resolved: 2.12 (`d10b7f5`). Lenkene går til privacy.claude.com (Commercial Customers og artikkelen om DPA) og trust.anthropic.com, sjekket samme dag.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-2-registrere-konto-logge-inn-og-godta-vilkarene.md`
  summary: S1b sier «Ved å gå videre godtar du våre brukervilkår», men det finnes ingen egen vilkårsside, og `vilkar_godtatt` har ingen versjon, så dialogen kan ikke vises på nytt når vilkårene endres.
  evidence: Teksten kommer fra prototypen. Versjonering står ikke i PRD-en, men §9 i personvernerklæringen lover varsel ved vesentlige endringer.
  status: gruppa bestemmer (2.12). S1b er nå en vanlig side (1.12), men teksten «godtar du våre brukervilkår» står fortsatt i `templates/kontoer/vilkar.html`. Enklest er å vise til personvernerklæringen i stedet for brukervilkår som ikke finnes. Versjonering av vilkårene er utenfor v1.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-6-slette-emne.md`
  summary: CSS kan ikke bygges på en maskin uten Tailwind-binæren: `scripts/bygg-css.sh` krever `tailwindcss` i PATH, og `npx @tailwindcss/cli@4.3.5` i repoet feiler med «Can't resolve 'tailwindcss'».
  evidence: I story 1.6 måtte `tailwindcss@4.3.5` og `@tailwindcss/cli@4.3.5` installeres i en midlertidig mappe og kjøres mot en kopi av `input.css`. Skriptet bør få en reserve med npx (eller en `package.json` med låste versjoner), så neste story som endrer CSS, kan bygge med én kommando.
  status: kjent begrensning (2.12). `scripts/bygg-css.sh` krever fortsatt `tailwindcss` i PATH eller `TAILWIND_BIN`. `static/css/app.css` er committet, så sensor trenger ikke bygge. Det gjelder bare gruppa når CSS-en endres, for eksempel etter brukertesten.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-6-slette-emne.md`
  summary: En opplasting som kjører samtidig som emnet slettes, kan skrive fila til disk før `Notat`-raden feiler, slik at fila blir liggende uten rad.
  evidence: Ikke verifisert, fordi opplasting først kommer i story 2.3. `last_opp` må sørge for at fila slettes hvis raden ikke kan lagres, eller lagre fila etter raden. Sjekkes når 2.3 skrives.
  resolved: i 2.3. `last_opp` i `studier/services/notater.py` låser emnet med `select_for_update` i en transaksjon og sletter fila (`_slett_fil`) hvis noe feiler etter at den er skrevet.
- source_spec: `_bmad-output/implementation-artifacts/spec-2-2-generere-med-modellen-eller-mock-svar.md`
  summary: Når svaret ender med `stop_reason == "max_tokens"`, er det avkuttet og blir `format`. Et nytt forsøk med samme `MAKS_TOKENS = 16000` feiler trolig på samme måte (ikke verifisert, middels).
  evidence: Det er uvisst om 30 spørsmål med begrunnelse og tenking ved `effort: "medium"` får plass i 16000 tokens. Det avgjøres ved første ekte kjøring av `lag_mocksvar`. Ender noen kall med `max_tokens`, øk `MAKS_TOKENS` (under SDK-grensen for kall uten streaming) eller bytt til streaming.
  resolved: målt i 6.4 (1.12). Alle svarene stoppet med `end_turn`, ingen med `max_tokens` (`ki-kvalitet-6-4.md`).
- source_spec: `_bmad-output/implementation-artifacts/spec-2-2-generere-med-modellen-eller-mock-svar.md`
  summary: Når `ki/mock/` committes, må vakten i `EkteMockfilerTest` (`skipTest` når manifestet mangler) fjernes. Det må også komme en test som kaller `generer` mot den ekte, upatchede `MOCK_MAPPE` for hvert testdokument.
  evidence: Utsatt med vilje etter beslutningen «Bygg nå, kjør senere» (25.11). Til da kan testmodus mangle mock-filer uten at CI feiler.
  resolved: vakten er fjernet. `EkteMockfilerTest` sjekker alle de ekte mock-filene med `sjekk(..., 30)` og `PROMPT_VERSJON`, og at manifestet dekker hvert testdokument. Testen kaller `sjekk` på filene, ikke `generer`.
- source_spec: `_bmad-output/implementation-artifacts/spec-2-3-laste-opp-notat.md`
  summary: Nytt emne (S16) med valgfrie filer (UX-DR34): opprett emnet og last opp hver fil med `last_opp` og samme regler som S6. Feiler én fil, opprettes ikke emnet, og ingen filer blir liggende.
  evidence: Skilt ut fra story 2.3 etter brukerens valg 25.11, slik at 2.3 blir mindre. Det kan leveres for seg, og det gjenbruker `valider_fil` og `last_opp` fra 2.3.
  status: kjent begrensning (2.12), ikke bygget i v1. S16 lager emnet uten filer, og notatene lastes opp på S4 etterpå. Det står også i `sluttkontroll-6-3.md` (S16 testet uten filer).
- source_spec: `_bmad-output/implementation-artifacts/spec-2-3-laste-opp-notat.md`
  summary: Opplastingsflyten i `static/js/opplasting.js` har ingen automatisk test. Det gjelder sjekken i nettleseren, valget mellom omdirigering og utbytting, fremdriften og S6c.
  evidence: Repoet har ikke noe testoppsett for JavaScript. Flyten ble prøvd manuelt i headless Edge i story 2.3. En Playwright-test eller lignende hører hjemme i en egen oppgave (for eksempel sammen med axe-testen i Epic 6).
  resolved: dekket av axe-testen i nettleser (6.3). `farequiz/tests_axe.py` driver flyten i Chromium: avvist fil i nettleseren, S6b med svaret holdt tilbake og S6c med forespørselen avbrutt (`page.route`). Testene venter på elementene flyten skal vise, så de feiler hvis den slutter å virke. Omdirigering og utbytting er ikke testet hver for seg.
- source_spec: `_bmad-output/implementation-artifacts/spec-2-5-feil-timeout-og-prov-igjen.md`
  summary: Feilhåndteringen på S8 i `static/js/fremdrift.js` har ingen automatisk test (melding ved `htmx:responseError`/`htmx:sendError` fra `#spor`, at `#spor` fjernes og at hendelser fra andre elementer ignoreres).
  evidence: Repoet har ikke noe testoppsett for JavaScript. Flyten ble kontrollert manuelt i headless Edge i story 2.5 (500 på `/steg/` ga meldingen, og ingen nye spørringer gikk). Hører sammen med det tilsvarende punktet for `opplasting.js` fra 2.3.
  resolved: dekket av axe-testen i nettleser (6.3). `test_s8_timeout`, `test_s8_feil_format` og `test_s8_ingen_serverkontakt` i `farequiz/tests_axe.py` venter på meldingen (`#fremdrift [role=alert]`), også når `/steg/` svarer 500.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-1-starte-og-svare-pa-en-quiz.md`
  summary: Story 3.3 må håndtere leverte økter i flyten fra 3.1. `steg` for en ferdig jobb kaller alltid `start_eller_fortsett_okt`, så en gammel S8-fane kan lage et nytt påbegynt forsøk etter levering. GET på S9 for en levert økt viser et skjema som kan redigeres. `except OktErLevert` i `sporsmal` har ingen view-test.
  evidence: Review av 3.1 (B3/E1, B7/E4, V3). Kan ikke nås før 3.3 kan levere. Forslag: `steg` sender til S7 når quizen har et levert forsøk og ikke noe påbegynt, S9 (GET og POST) for en levert økt sender til resultatsiden, og en view-test patcher `lagre_svar` til å heve `OktErLevert`.
  resolved: i 3.3. `steg` sender til S7 når quizen har et levert forsøk og ikke noe påbegynt (`studier/views.py`, «Gammel S8-fane etter levering»). S9 og S10 sender en økt som ikke er påbegynt, til resultatet. View-testen står i `studier/tests/test_levering.py` (patcher `lagre_svar` med `OktErLevert`).
- source_spec: `_bmad-output/implementation-artifacts/spec-3-2-regelen-for-feilbanken.md`
  summary: En kildesjekk som slår ut hvis `registrer_svar` kalles fra noe annet enn `lever_okt` (AD-2: påbegynte forsøk skal aldri påvirke feilbanken).
  evidence: Review av 3.2 (B9). `lever_okt` finnes ikke før story 3.3, så sjekken legges til der, på samme måte som `EnesteStedTest` i `studier/tests/test_feilbank.py`.
  resolved: i 3.3. Testen i `studier/tests/test_levering.py` («`lever_okt` er eneste sted som kaller `registrer_svar`») feiler hvis noe annet kaller den.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-3-levere-og-se-resultatet.md`
  summary: Produktspørsmål for 3.4: «N spørsmål er lagt i feilbanken» på S11 teller bare `lagt_i`, så et lært spørsmål som besvares feil (`nullstilt`) og kommer tilbake i feilbanken, telles ikke.
  evidence: Review av 3.3 (B1). Spec 3.3 definerer N som antall `lagt_i`. `Svar.hendelse` skiller ikke `nullstilt` fra lært og fra i feilbanken, så en endring krever en beslutning (ny hendelse, egen tekst eller å godta det). Kan først skje når en quiz tas på nytt (story 3.4).
  status: kjent begrensning (2.12). `resultat` i `studier/views.py` teller fortsatt bare `Hendelse.LAGT_I`. Det gjelder bare et spørsmål som var lært og så besvares feil igjen. Feilbanken, telleren på «Øv på feil (N)» og dekningsgraden er riktige. Det er bare setningen på S11 som kan vise ett for lite.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-4-ta-en-quiz-pa-nytt.md`
  summary: Epic 4 (4.2) må skjule «Ta på nytt» på S11 for øvingsøkter. Skjemaet bruker `{% url 'studier:start_quiz' okt.quiz_id %}`, og `quiz` er alltid `None` for `type=oving`.
  evidence: Review av 3.4 (B1). Kan ikke nås ennå, for ingen tjeneste lager `oving`-økter. Når 4.2 gjenbruker S11, gir første leverte øvingsøkt `NoReverseMatch` (500). Forslag: `{% if okt.quiz_id %}` rundt skjemaet, og en test.
  resolved: i 4.2. `templates/studier/resultat.html` har `{% if okt.quiz_id %}` rundt skjemaet, og `studier/tests/test_oving_resultat.py` sjekker at øvingsresultatet ikke har noen `/start/`-lenke.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-4-ta-en-quiz-pa-nytt.md`
  summary: Story 3.5 må også se på «Ta på nytt» på S11. Når quizen har et påbegynt forsøk, fortsetter knappen det i stedet for å lage et nytt, akkurat som på S7.
  evidence: Review av 3.4 (B4). AC 3 i 3.4 krever at et påbegynt forsøk fortsettes, så oppførselen er riktig. Det er bare teksten som kan villede, for eksempel fra et eldre resultat. 3.5 bytter S7-knappen til «Fortsett», og S11 bør følge samme regel.
  resolved: i 3.5. Knappen på S11 viser «Fortsett» når quizen har et påbegynt forsøk (`har_pabegynt`), ellers «Ta på nytt». Testene står i `studier/tests/test_fortsette.py`.
- source_spec: `_bmad-output/implementation-artifacts/spec-3-4-ta-en-quiz-pa-nytt.md`
  summary: Sekundærknappene («Forrige» på S9 og «Ta på nytt» på S11) har grå kant og tekst. DESIGN.md (`button-secondary`) sier grønn kant og tekst på gjennomsiktig bakgrunn.
  evidence: Review av 3.4 (B7). «Forrige» har avveket siden 3.1. Rettingen krever nye klasser (`border-accent-strong`), og da må `app.css` bygges på nytt med Tailwind. Begge knappene bør rettes samtidig.
  resolved: i designløkka (1.12). Gruppas DESIGN.md (`ux-G82-bull-knold-skjerven-2026-11-11`) beskriver nå sekundærknappen som kremhvit med brun kant, og det er slik «Forrige» ser ut. «Ta på nytt» på S11 er en hovedknapp. Christians eldre DESIGN.md (`…-2026-11-15-christian`) har fortsatt grønn kant, men gjelder ikke lenger.
- source_spec: `_bmad-output/implementation-artifacts/spec-6-2-readme-og-test-med-ny-klone.md`
  summary: CI-steget «requirements.txt er i takt» kan feile falskt hvis uv-versjonen i CI (siste fra `setup-uv`) formaterer `uv export` annerledes enn den lokale (0.12.21).
  evidence: Review av 6.2 (E2), ikke påvist (maybe-false, medium hvis sant). Avgjøres ved første CI-kjøring av PR-en. Feiler steget uten at avhengighetene er endret, kan versjonen låses med `with: version: "0.12.21"` i `astral-sh/setup-uv`.
  resolved: sjekket 2.12. Steget «requirements.txt er i takt» er grønt med `astral-sh/setup-uv@v10.3.3` (kjøring 46895396284 på `5cbc9c5`), så eksporten er lik. Versjonen er ikke låst. Feiler steget senere uten at avhengighetene er endret, lås den som foreslått over.

- source_spec: `_bmad-output/implementation-artifacts/spec-7-2-ove-pa-feil-for-et-helt-emne.md`
  summary: Kjør axe-testene i nettleseren (`manage.py test --tag nettleser`) etter Epic 7, særlig for den nye seksjonen «Øv på feil» på S4.
  evidence: Chromium for Playwright er ikke installert på maskinen der 7.1–7.3 ble bygget, så testene er hoppet over.
  resolved: kjørt 30.11 etter UU-rettingene (`a04bed1`), 45 tester OK.

- source_spec: none
  summary: Slette et notat inne i et emne, ikke bare hele emnet (tilbakemelding fra Magnus 3.12).
  evidence: Skilt ut fra samme forespørsel som S4-overskriften fordi det er et eget mål som kan leveres alene, og som endrer AD-14 (sletting bare via emnet). Bygges som neste spec i samme økt.
  resolved: 3.12 i `spec-slette-notat.md`. `slett_notat` i `studier/services/sletting.py`, S13b på `/notater/<id>/slett/`, og testene i `studier/tests/test_slett_notat.py`. FR-10 er tilbake i PRD-en.
- source_spec: none
  summary: Navigasjonspanel til venstre på brede skjermer med emner, notater og quizer som kan kollapses (tilbakemelding fra Magnus 3.12).
  evidence: Skilt ut fra samme forespørsel som S4-overskriften fordi det er et eget mål som endrer den felles sidemalen på alle sider. Bygges etter sletting av notat i samme økt.
  resolved: 3.12 i spec-navigasjonspanel.md (panel fra lg med emner, notater og quizer som kan åpnes og lukkes).
- source_spec: `_bmad-output/implementation-artifacts/spec-slette-notat.md`
  summary: Ingen bekreftelse etter sletting av notat (S13b) eller emne (S13). Man havner på S4 eller S3 uten statusmelding, og skjermleserbrukere får ikke vite at slettingen gikk.
  evidence: Review av slette-notat (BH9). S13 har det samme mønsteret fra før, og EXPERIENCE.md sier ingenting om tilbakemelding etter sletting. Forslag: en statusmelding med `role="status"` på målsiden, for eksempel med Djangos messages.
  resolved: 6.12.2026 i spec-bekreftelse-etter-sletting.md (statusmelding med `role="status"` og fokus på S4 og S3, med Djangos messages). Testes i `studier/tests/test_bekreftelse_sletting.py`.
- source_spec: `_bmad-output/implementation-artifacts/spec-zip-opplasting.md`
  summary: For en PDF over 20 MB trekkes teksten ut med pypdf både i steget `leser` og i steget `lager`, uten tidsgrense. En svært stor PDF kan bruke mye av fristen på 120 s.
  evidence: Review av zip-opplasting (EC7), maybe-false. Tiden for uttrekket er ikke målt. Det avgjøres ved å måle `les_fil` på en ekte PDF på 40–50 MB. Er den treg, kan teksten trekkes ut én gang, eller fristen sjekkes etter `les_fil`.
- source_spec: `_bmad-output/implementation-artifacts/spec-sammendrag-og-begrepsliste.md`
  summary: Ingen test av at S8b sender videre til S4 for en ZIP-opplasting fra før FR-36, der notatene mangler `Sammendrag`-rad (`mangler` regnes som ferdig i `_alt_klart`).
  evidence: Review av sammendrag (VG2). Alle ZIP-tester lager notatene med `last_opp`, som alltid lager raden. Det gjelder bare opplastinger fra før 6.12.2026, og S8b har lenken «Gå til emnet».
- source_spec: `_bmad-output/implementation-artifacts/spec-pptx-og-bilder.md`
  summary: `les_fil` kjøres både i `_leser` og i `_lager`, så et bilde dekodes, roteres, skaleres ned og kodes på nytt to ganger per jobb (og to ganger til for sammendraget).
  evidence: Review av pptx-og-bilder (VG-annet). Det henger sammen med det utsatte punktet om PDF-er over 20 MB (spec-zip-opplasting, EC7). Én felles løsning er å la `_leser` bare sjekke at fila finnes og er gyldig, og la `_lager` lese den.
