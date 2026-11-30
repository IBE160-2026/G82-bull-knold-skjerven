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

### Åpne punkter
- S3 og S4 må sjekkes visuelt i nettleseren (360 px, tastatur).
- D6 (feilfarge `#963D1C`), og trolig MAR-09/MAR-10 (toppfeltet), krever at CSS-en bygges på nytt. Tailwind v4-CLI-en må installeres (`TAILWIND_BIN`).
- Resten av funnene i den samlede fila er åpne. D2 og D3 må gjennom `bmad-correct-course` først.
