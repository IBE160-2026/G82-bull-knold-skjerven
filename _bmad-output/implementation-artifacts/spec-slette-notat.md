---
title: 'Slette et notat i et emne'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '588efd2fc0f9748654cb85fe198841f330703be4'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** I dag kan man bare slette et helt emne (FR-6). Et notat man har lastet opp feil eller ikke trenger, blir stående (tilbakemelding fra Magnus 3.12). Det snur gruppas beslutning fra 11.11 (FR-10 ble fjernet).

**Approach:** «Slett notat» på notatsiden (S7) går til en bekreftelsesside (S13b), som S13 for emner. Den sier hva som slettes: notatet med fila, quizene, forsøkene, feilbanken og historikken. Etter sletting kommer man til emnesiden (S4). Andre notater og dekningsgraden deres påvirkes ikke.

## Boundaries & Constraints

**Always:**
- **Tjenesten:** Én tjenestefunksjon `slett_notat(notat)` gjør slettingen i `transaction.atomic`. Den sletter fila i `on_commit` med den samme filslettingen som `slett_emne`, uten kopi (AD-1, AD-14).
- **Øving for et helt emne:** Den kan inneholde spørsmål fra notatet. Slike spørsmål fjernes fra `Okt.innhold`. For en levert økt regnes `poengsum` og `antall` på nytt fra svarene som er igjen. En økt som blir tom, slettes.
- **Tilgang og bekreftelse:** Notatet hentes med `hent_egen` (404 for andres notat). Sletting skjer bare med POST. GET viser bekreftelsen, og «Avbryt» kommer før «Slett» i tab-rekkefølgen (NFR-8).
- **Dokumentene:** PRD-en, arkitekturen og EXPERIENCE.md oppdateres i samme endring.

**Never:**
- Ingen sletting av enkeltquizer.
- Ingen popup.
- Ingen angring.
- Ingen endring av `slett_emne`, bortsett fra at filslettingen deles.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Slette | POST på eget notat med quizer, forsøk og feilbank | Notatet og alt under det er borte, fila slettes etter commit, og man sendes til S4 | N/A |
| Andre notater | Emnet har to notater, og A slettes | B, quizene, historikken, feilbanken og dekningsgraden til B er uendret | N/A |
| Påbegynt emneøving | Øvingen inneholder spørsmål fra A og B | Bare spørsmålene fra B er igjen, og økten kan fortsettes og leveres | N/A |
| Levert emneøving | Resultatet hadde spørsmål fra A og B | Resultatsiden viser bare B-radene, med poengsum fra dem, og gir ikke 500 | N/A |
| Emneøving med bare A | Øvingen inneholder bare spørsmål fra A | Økten slettes | N/A |
| Aktiv generering | En jobb pågår for notatet | Jobben slettes med notatet, og S8 viser sluttfragmentet (AD-9) | N/A |
| Andres notat | GET eller POST på et annet brukers notat | 404, ingenting slettes | `hent_egen` |
| GET | Bekreftelsessiden | Siden viser antall quizer og at historikken slettes, og ingenting slettes | N/A |

</frozen-after-approval>

## Code Map

- `studier/services/emner.py` -- `slett_emne` og `_slett_filer` er mønsteret. Flytt filslettingen så begge kan bruke den.
- `studier/services/notater.py` -- eier `Notat` (`last_opp`, `gi_nytt_navn`). `slett_notat` legges her.
- `studier/models.py` -- `Okt.notat` (CASCADE, null for emneøving) og `Okt.innhold` (JSON med spørsmåls-ID-er). `Svar.sporsmal` og `Feilbankrad.sporsmal` er CASCADE.
- `studier/views.py` -- `slett_emne` (l. 141) er mønsteret for viewet. `resultat` (ca. l. 715) slår opp `svar_per_sporsmal[rad["sporsmal"]]` og krasjer hvis innholdet peker på slettede spørsmål.
- `studier/urls.py` -- `notater/<int:pk>/slett/`, name `slett_notat`.
- `templates/studier/slett_emne.html` -- malen for S13. `slett_notat.html` følger den.
- `templates/studier/notat.html` -- l. 131: «Endre notatnavn» nederst. «Slett notat» som rød boks over den, som på S4 (SAM-04).
- `studier/tests/test_slett_emne.py` -- mønsteret for testene (on_commit og filer).
- `prd.md` -- FR-6 (l. 124), FR-10 (l. 159–160) og utenfor omfang (l. 382).
- `ARCHITECTURE-SPINE.md` -- AD-1, AD-14, AD-16 (unntak for innhold ved sletting av notat) og URL-konvensjonen.
- `EXPERIENCE.md` -- skjermlista (l. 35), sletting (l. 121) og UU-tabellen (l. 151).

## Tasks & Acceptance

**Execution:**
- [x] `studier/services/notater.py` -- `slett_notat` som over, og en delt filsletting brukt av `slett_emne` -- AD-14
- [x] `studier/views.py`, `studier/urls.py`, `templates/studier/slett_notat.html` -- S13b, med brødsmuler «Oversikt › emne › notat › Slett notat» og «Tilbake til notatet» -- som S13
- [x] `templates/studier/notat.html` -- «Slett notat» som rød boks over «Endre notatnavn» -- SAM-04-mønsteret
- [x] `studier/tests/test_slett_notat.py` -- alle radene i matrisen, og at fila slettes bare etter commit
- [x] `prd.md` -- FR-10 «Slette notat» tilbake (samme ID). Endre FR-6 og omfangslista (quizer kan fortsatt ikke slettes alene)
- [x] `ARCHITECTURE-SPINE.md` -- AD-1, AD-14, unntaket i AD-16 og URL-en (`updated` og «Endret 3.12»). Memlog-linje
- [x] `EXPERIENCE.md` -- S13b i skjermlista, sletting og UU-tabellen

**Acceptance Criteria:**
- Given et notat med quizer, when brukeren trykker «Slett notat» på S7 og bekrefter, then er notatet borte fra S4, S3 og navigasjonen, og dekningsgraden for emnet regnes bare av de andre notatene.
- Given full testsuite, when `manage.py test` og `ruff check` kjøres, then er alt grønt.

## Design Notes

Hvorfor fjerne spørsmålene fra emneøvinger i stedet for å slette øktene: Om en levert emneøving slettes, forsvinner riktige svar på spørsmål fra andre notater. Da kan dekningsgraden deres gå ned («dekket» krever et riktig svar i en levert økt, AD-4). FR-6 sier at andre data ikke skal påvirkes av sletting.

## Verification

**Commands:**
- `uv run python manage.py test` -- expected: alle OK
- `uv run ruff check . && uv run ruff format --check .` -- expected: grønt

## Implementation Notes

- Implementert av en underagent. 663 tester OK, ruff grønn. axe 46 OK etter `playwright install chromium` (Playwright 1.65.2 trengte bygg 1255).
- Valg: «Tilbake til {notat.navn}» som tilbake-lenke. AD-3 er også oppdatert, sammen med kommentarer i `models.py`, `feilbank.py` og `settings.py`.
- Etter review: `slett_notat`, `_fjern_fra_emneovinger` og `slett_filer` er flyttet til `studier/services/sletting.py`, så kildesjekken for AD-14 bare tillater `emner.py` og `sletting.py`.
- `hover:opacity-90` på «Slett notat» (og på «Slett emne» fra før) finnes ikke i bygget `app.css`. Feilen fantes fra før, og den tas i UI-løkka når CSS-en bygges på nytt.

## Spec Change Log

## Review Triage Log

Tre lag: Blind Hunter (12 funn), Edge Case Hunter (2) og Verification Gap (0 hull).

- **EC1 og BH1, kappløp mellom faner** (svar eller levering mens notatet slettes i en annen fane): low, avvist. Vinduet er bare tiden mellom oppslaget og transaksjonen i én POST. POST leser økten på nytt. Et svar fra en gammel side gir `SvarAvvist`, fordi alternativet ikke hører til spørsmålet på den nye posisjonen. Rettingen ville kreve nye vakter.
- **EC2, utdatert `innhold` i `lever_okt`:** low, avvist. Samme vindu som EC1.
- **BH2, teksten på S13b nevner ikke emneøvinger:** low, patch. En setning er lagt til.
- **BH3, FR-10 mangler følgene og hvor man havner:** low, patch.
- **BH4, `Binds` i AD-3 og AD-16 mangler FR-10:** low, patch.
- **BH5, planleggingsdokumentene:**
  - `epics-christian.md` og `deferred-work.md`: low, patch.
  - Egen sprint change proposal: avvist. Brukeren godkjente specen direkte, og PRD, arkitektur og UX er oppdatert i samme endring.
- **BH6, kildesjekken tillater hele `notater.py`:** medium, patch. Flyttet til `services/sletting.py`.
- **BH7, `slett_filer` i `notater.py` med feil logger for emnesletting:** low, patch. Samme flytting.
- **BH8, logglinja etter `atomic` logger også ved tilbakerulling:** low, patch. Flyttet inn i `on_commit`.
- **BH9, ingen bekreftelse etter slettingen:** medium, defer. Samme mønster som S13 fra før, og står i `deferred-work.md`.
- **BH10, ytelse i `_fjern_fra_emneovinger`:** low, avvist. Et emne har få økter, og koden er lineær.
- **BH11, flere småtester** (HEAD, GET på emneøvinger, meldt spørsmål ved ny poengsum): low, avvist. Verification Gap fant ingen hull i oppførselen, og HEAD dekkes av `test_tilgang_urler`.
- **BH12:**
  - FR-6 i stedet for FR-10 i docstringene: low, patch.
  - `sist_endret` oppdateres ikke: low, avvist. Feltet sorterer «Fortsett der du slapp», og en sletting er ikke at brukeren har jobbet med økten.
