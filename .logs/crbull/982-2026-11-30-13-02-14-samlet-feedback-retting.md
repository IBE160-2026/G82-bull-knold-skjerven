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

### Åpne punkter
- S3 og S4 må sjekkes visuelt i nettleseren (360 px, tastatur).
- Epic 7 er bygget (7.1, 7.2 og 7.3 i `review`). Alt må sjekkes i nettleser: dekningsgraden på S3/S4/S7, «Gi nytt navn» på S7 og «Øv på feil» for emnet på S4 og S12.
- Axe-testene i nettleseren (`--tag nettleser`) må kjøres etter Epic 7. Chromium for Playwright er ikke installert her.
- Alle i gruppa må kjøre `uv run python manage.py migrate` etter pull, fordi 7.3 og 7.2 har nye migreringer (0002 og 0003).
- Resten av den samlede fila er åpen: UU-funnene (MAR-04, MAR-06, MAR-07, MAR-08, MAR-09/10), MAG-02, MAG-04, MAG-05, MAG-10, MAG-11, MAR-05 (forsinkelse i testmodus), D6.3 (feilfarge) og SAM-01.
- MAG-09: Magnus prøver å gjenskape og noterer stegene.
