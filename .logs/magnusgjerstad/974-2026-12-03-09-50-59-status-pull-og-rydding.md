# Status, pull og rydding av åpne punkter

## 2026-12-03 kl. 09:50 — MagnusGjerstad

### Oppgave
Sjekke siste status på prosjektet, pulle `main` og rydde i åpne punkter, så lista viser det som faktisk gjenstår før fristen 15.12.

### Plan
- Lese `sprint-status.yaml`, `issues.md` for begge brukerne og loggene på `origin/main`.
- `git pull --ff-only` på `main`.
- Sjekke hvert åpent punkt i min `issues.md` mot koden, `deferred-work.md`, `ki-kvalitet-6-4.md`, `sluttkontroll-6-3.md`, feedbackfilene og Christians logger. Punktet lukkes bare når løsningen kan vises med en commit eller et dokument.

### Resultat
- `main` er fast-forwardet fra `1e7771b` til `058c6f2`, som er 130 commits. Det meste er Christians arbeid 26.11–2.12: manuell test og retting, Epic 7, designløkka, 6.4 og 2.2 mot ekte modell, klonetesten på Windows, UU-etterkontrollen og gjennomgangen av `deferred-work`.
- `sprint-status.yaml` var allerede ryddet av Christian (`699f1f6`). Epic 1, 2, 3, 4, 5 og 7 er done. I epic 6 står 6.2 og 6.3 i `review` og 6.5 i `in-progress`. Jeg endret ingenting der.
- `issues.md`:
  - 26 punkter er krysset av, hvert med en kort begrunnelse og commit eller kilde:
    - 23 er løst, blant annet 6.4-målingene, `lag_mocksvar`, PRD for D2/D3/D5, designløkka, feilfargen, lenkene i personvernerklæringen, stilen på S1/S2/S1b/S15, «spørsmål N av M» (D6.4) og nettlesersjekkene på 360 px fra [uu-etterkontroll-6-3](../crbull/979-2026-12-02-14-15-00-uu-etterkontroll-6-3.md).
    - Ett punkt (`seed_testdata` på ekte) sto åpent selv om teksten sa at det var løst.
    - To er merket «utgått»: axe på `prototype/index.html` og `technology.md` (FastAPI + Next.js).
  - S16 med filer er lukket som kjent begrensning, slik `deferred-work.md` gjør.
  - Seks åpne punkter har fått en status for 3.12: Ola Normann, «brukervilkår», klonetest (macOS/Linux gjenstår), skjermleser i 6.3, brukertesten (senest 9.12) og MAG-09.
  - 17 punkter står åpne.
- Sjekket i koden 3.12:
  - «Ola Normann» står fortsatt i `templates/kontoer/personvern.html`.
  - Henrik-linjen står fortsatt i README-en (linje 125).
  - `les_fil` leser fortsatt bare avsnitt i DOCX.
  - «Ta på nytt» på S11 har ingen lås når alle spørsmålene er meldt. Det har bare S7.
  - `/jobber/<id>/steg/` gir fortsatt 200 for ukjent jobb og 404 for en annens.

### Åpne punkter
Ingen nye. Det som gjenstår før levering, står allerede i `issues.md`. De viktigste er brukertesten 6.5 (senest 9.12), klonetest på macOS/Linux (6.2), skjermleser (6.3), kontaktpersonen og «brukervilkår» i personvernerklæringen, Henrik-linjen i README-en og nettlesersjekken av MAG-01/MAR-01/MAR-02.
