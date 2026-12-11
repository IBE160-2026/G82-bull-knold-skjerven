# Avsluttende oppsummering: sluttkontroll og klonetest

## 2026-12-11 — martinskjerven

### Oppgave
Sjekke at appen er klar for innlevering 15.12 kl. 15, med sluttkontroll (6.3), klonetest (6.2) og manuell test med skjermleser og zoom.

### Plan
- Klonetest på Mac fra ny klone, etter README-en, uten `.env`.
- Sluttkontroll (6.3) på rettet versjon: VoiceOver, tastatur, zoom og smal skjerm.
- Gå gjennom funnene i `test_feedback_martin.md` og merke hva som er rettet.

### Resultat
- **Klonetest (6.2):** Gjennomført på Mac 11.12. Klonen går fra README uten `.env`, databasen seedes, innlogging og Oversikt fungerer. 6.2 kan settes til `done`.
- **Sluttkontroll (6.3):** Punkt 1, 2, 3, 4, 5, 8, 10, 11, 13, 14, 15 og 16 er OK. Punkt 6, 7, 9 og 12 er hoppet over med begrunnelse i tabellen.
- **Funn:** MAR-04, 06, 07, 08, 09 og 10 er rettet, og bekreftet med VoiceOver og zoom. MAR-01 og MAR-02 er rettet med PR #18.
- **Brukervilkår:** PR #19 er merget til `main`. S1b peker til en eksisterende side.
- **Personvern:** Kontaktperson er gruppas tre medlemmer. Teksten lover bare det v1 gjør.

### Åpne punkter
- **Brukertest (6.5):** Gjennomført av Christian. Filen `brukertest-6-5.md` må være fylt ut før innlevering.
- **Refleksjonsrapport:** Skrives individuelt, og leveres som `.md` på Wiseflow innen 15.12.
- **Sluttkontroll punkt 6, 7, 9 og 12:** Ikke testet i testmodus. Begrunnelse er i tabellen.
- **MAR-03 («brukte link») og MAR-05 (S8 for rask i testmodus):** Åpne punkter for gruppa.
- **Status for 6.2:** Settes til `done` etter at klonetesten er ført.
- **DPA med Anthropic:** Ikke nødvendig for innlevering, siden tjenesten ikke publiseres offentlig.
