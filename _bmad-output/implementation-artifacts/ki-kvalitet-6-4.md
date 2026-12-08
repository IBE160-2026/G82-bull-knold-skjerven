# KI-kvalitet og genereringstid 6.4

Story 6.4, spec `spec-6-4-ki-kvalitet-og-genereringstid.md`. Krav: SM-2, SM-4, FR-12, FR-15, NFR-7.

Fylt ut 1.12.2026 etter kjøringene mot ekte modell. Rapportene fra kommandoen ligger i `ki-kvalitet/` og er grunnlaget.

## Slik kjører du målingen

Krever gruppas API-nøkkel og koster API-kall (15 kvalitetskall og 3 tidskall med standardvalgene). Sett `ANTHROPIC_API_KEY` og `TESTMODUS=0` i `.env` først.

    uv run python manage.py maal_ki_kvalitet

Kommandoen skriver `ki-kvalitet/ki-kvalitet-<dato-og-tid>-<modell>-<effort>.md` her i mappen. Rapporten committes sammen med den utfylte malen. Den inneholder bare spørsmålene modellen laget, aldri filinnholdet eller nøkkelen. Valg:

- `--antall N`: spørsmål per quiz i kvalitetskjøringen, 1–30 (standard 10, altså 150 spørsmål å vurdere).
- `--runder N`: antall tidsmålinger med 30 spørsmål fra `html-struktur-og-semantikk.pdf` (standard 3).
- `--modell NAVN`: overstyrer `KI_MODELL`, for eksempel `claude-haiku-5-5` for å sammenligne med Haiku.
- `--effort low|medium|high`: overstyrer `EFFORT` under kjøringen, for å prøve en annen verdi før den endres i koden.
- `--ut MAPPE`: en annen mappe for rapporten.

Eksempel som sammenligner Haiku med lavere effort:

    uv run python manage.py maal_ki_kvalitet --modell claude-haiku-5-5 --effort low

Endres `EFFORT`, prompten eller skjemaet i `ki/generering.py` etterpå, økes `PROMPT_VERSJON`, fingeravtrykket i `PromptVersjonTest` oppdateres, og mock-svarene lages på nytt med `uv run python manage.py lag_mocksvar`. Så kjøres `seed_testdata` og testen med ny klone fra story 6.2 igjen.

## 1. Oppsett

Målingen ble kjørt to ganger 1.12.2026. Første kjøring (`PROMPT_VERSJON` 1) viste at quizer med 30 spørsmål feilet. Etter rettingen (se avsnitt 5 og 7) ble den kjørt på nytt med `PROMPT_VERSJON` 2. Tallene under gjelder den andre kjøringen, med mindre noe annet står.

| | |
|---|---|
| Dato | 01.12.2026, kl. 14:25 (versjon 1) og 15:03 (versjon 2) |
| Modell | `claude-sonnet-5-5` |
| `PROMPT_VERSJON` | 1 i første kjøring, 2 i andre |
| `effort` | `medium` |
| `MAKS_TOKENS` | 16000 |
| Rapport | [versjon 1](ki-kvalitet/ki-kvalitet-2026-12-01-14-25-37-claude-sonnet-5-5-medium.md) og [versjon 2](ki-kvalitet/ki-kvalitet-2026-12-01-15-03-48-claude-sonnet-5-5-medium.md) |
| Kjørt av | Christian (kjørt av Claude i Christians økt) |

## 2. SM-4: form

Alle quizene besto `sjekk` i begge kjøringene: nøyaktig valgt antall, tre ulike alternativer, ett riktig og ingen like spørsmål. Alle svarene stoppet med `end_turn`, så ingen ble kuttet av (`max_tokens`).

| | |
|---|---|
| Quizer som besto | 15 av 15 (begge kjøringene) |
| Feil | Ingen i kvalitetskjøringen med 10 spørsmål. Tidskallene med 30 spørsmål feilet i versjon 1, se avsnitt 5. |

## 3. SM-2: kvalitet

Fra den manuelle vurderingen i rapporten for versjon 2. **Vurderingen er laget av Claude og godkjent av Christian 1.12.2026.** Claude leste alle 150 spørsmålene og sjekket de usikre mot teksten i testdokumentene (`scripts/lag_testdokumenter.py`).

| | |
|---|---|
| Vurderte spørsmål | 150 |
| Gode spørsmål | 149 |
| Andel | 99,3 % (mål ≥ 90 %) |
| Vurdert av | Claude (utkast), godkjent av Christian 1.12.2026 |

### Eksempler på dårlige spørsmål

- **html-struktur-og-semantikk / vanskelig, nr. 6 (tvetydig):** «Siden ligger i /blogg/innlegg.html. Hvilken lenke peker til index.html i mappen over?» Fasiten `../index.html` er riktig. Men alternativ B, `/index.html`, peker også til index.html én mappe opp, fordi mappen over `/blogg/` er roten. B er bare galt på grunn av tillegget «som alltid peker til samme mappe». Begrunnelsen nevner `om.html`, som ikke er et alternativ.
- **Merknad uten trekk:** javascript-og-dom / vanskelig, nr. 1 bruker «she» om utvikleren. Spørsmålet er godt, men en kjønnsnøytral tekst hadde vært bedre.

Ingen spørsmål er meldt som feil i appen (4.3) ennå.

## 4. Språk (FR-12)

Alle quizene hadde ventet språk i begge kjøringene: `en` for `javascript-og-dom.txt` og `nb` for de fire andre. Spørsmål, alternativer og begrunnelser i JS-quizene er på engelsk. Det er ingen avvik.

## 5. Genereringstid (FR-15, NFR-7)

30 spørsmål fra `html-struktur-og-semantikk.pdf`, middels.

**Versjon 1: alle tre rundene feilet med `format`.** Modellen laget 29, 28 og 29 spørsmål, ikke 30, på 53 s per kall. I appen ville en quiz med 30 spørsmål da feilet to ganger på rad, først og så på det automatiske nye forsøket, og etter rundt 110 s fått «Klarte ikke å lage en gyldig quiz». En ekstra prøve med 20 spørsmål ga 19 i to av tre kall (43–49 s). Med 10 spørsmål besto alle. Modellen teller altså feil med ett eller to når antallet blir stort. Å senke maks til 20 ville derfor ikke løst det.

**Retting (`PROMPT_VERSJON` 2):** Modellen bes om noen ekstra spørsmål (`ekstra(antall)` = 2 ved 5–14, 3 ved 15–29 og 4 ved 30), og svaret kuttes til valgt antall før `sjekk`. Prompten og skjemaet er ellers uendret. Mock-svarene er laget på nytt. Alle 15 med 30 spørsmål besto på første forsøk, på 47–65 s.

**Versjon 2:**

| | |
|---|---|
| Runder | 3, alle OK |
| Typisk (median) | 57,2 s |
| Lengste | 58,2 s (65 s for det tregeste mock-kallet med 30 spørsmål) |
| Mot 120 s | Godt under for ett kall. Hvis første forsøk feiler med `format`, blir to kall rundt 115–130 s, nær eller over fristen. Det skjedde ikke i noen av de 21 kallene med 30 spørsmål etter rettingen. |

Kvalitetskallene med 10 spørsmål tok 32–45 s (31–40 s i versjon 1). De ekstra spørsmålene gjør kallene noen sekunder tregere.

## 6. Valg og begrunnelse

### Hel PDF eller uttrukket tekst

Appen bør fortsette å sende PDF-en hel. Lysbilde-PDF-en (`css-layout-lysbilder`) og den skannede PDF-en uten tekstlag (`http-skannet`) ga like gode spørsmål som tekst-PDF-en, med riktig språk og ingen formatfeil. Den skannede PDF-en hadde ikke gitt noe med uttrukket tekst. Tiden er omtrent den samme for alle dokumentene (31–45 s for 10 spørsmål), så det er ingen tidsgevinst som veier opp.

### Sonnet eller Haiku

Haiku er ikke kjørt. Sonnet når målet med god margin, med 99,3 % gode spørsmål i utkastet, og holder seg godt under 120 s med 30 spørsmål. Det er derfor ingen grunn til å bytte nå. En sammenligning kan kjøres med `--modell claude-haiku-5-5` hvis gruppa vil ha kortere ventetid.

## 7. Konklusjon

| | |
|---|---|
| `effort` | Beholdes som `medium` |
| `MAKS_TOKENS` | Beholdes som 16000. Ingen svar ble kuttet av, heller ikke med 34 bestilte spørsmål. |
| Modell | `claude-sonnet-5-5` beholdes |
| PRD-endring | Ingen. Maks 30 spørsmål (FR-11) beholdes etter rettingen. |
| Ny `PROMPT_VERSJON` og mock-svar | Ja: `PROMPT_VERSJON` 2 med ekstra spørsmål som kuttes til valgt antall, og nye mock-svar (commit `93128d0`). `seed_testdata` og testen med ny klone fra 6.2 bør kjøres igjen. |

## 8. Tillegg 7.12: ekte forelesningsnotater

Målingen over brukte gruppas egne testdokumenter. 7.12 kjørte Magnus og Claude appens KI-funksjoner på tre ekte forelesninger fra andre emner, for å se om quiz og sammendrag (FR-36) holder på notater gruppa ikke har laget selv. PDF-ene og spørsmålene er ikke committet, fordi forelesningene tilhører emnene de kommer fra.

**Oppsett:**
- **Kommando:** `uv run python scripts/test_ekte_modell.py ut.json <pdf> ...`
- **Funksjonene:** de samme som jobben bruker: `les_fil`, `generer` + `sjekk` og `oppsummer`.
- **Frist:** 120 s, som `TIDSFRIST`.
- **Versjoner:** `claude-sonnet-5-5`, `PROMPT_VERSJON` 2 og `OPPSUMMERING_VERSJON` 1.
- **Kall per dokument:** sammendrag, quiz med 30 spørsmål på middels og quiz med 10 spørsmål på lett og vanskelig.

| Dokument | Størrelse | Språk | Sammendrag | 30 middels | 10 lett | 10 vanskelig |
|---|---|---|---|---|---|---|
| AIKI100, tilstandsrom (lysbilder, mest bilder) | 1,5 MB | nynorsk | OK, 18 s | OK, 60 s | OK, 18 s | OK, 24 s |
| IBE430, forelesning 2 (lysbilder) | 3,1 MB | bokmål | OK, 21 s | OK, 53 s | OK, 21 s | OK, 31 s |
| IBE430, forelesning 4, innkjøp (lysbilder) | 3,7 MB | bokmål | OK, 28 s | OK, 49 s | OK, 21 s | OK, 31 s |

**Resultat:**
- **Kallene:** alle 12 besto `sjekk`, stoppet med `end_turn` og brukte under halve fristen. Det lengste kallet tok 60 s.
- **Sammendragene:** hvert sammendrag har 6 avsnitt og 15 begreper, som er taket i `sjekk_sammendrag`.
- **Språk:** quiz og sammendrag for AIKI100 kom på nynorsk (`nn`), samme språk som notatet.
- **Lysbilder:** AIKI100-PDF-en har bare 5 800 tegn uttrekkbar tekst. Likevel brukte spørsmålene tall som bare står i figurene, for eksempel kostnadene i søkegrafen. Det støtter valget om å sende PDF-en hel (avsnitt 6).

**Manuell vurdering:** laget av Claude 7.12, gått over og godkjent av Magnus 8.12. 148 av 150 spørsmål er gode (98,7 %). Målet er 90 %, og alle spørsmålene har ett riktig svar. To spørsmål er underkjent:
- IBE430-4, middels: «Hvem lager purchase requisition-dokumentet, og hvilken informasjon fylles ut av innkjøp?» spør om to ting, men alternativene svarer bare på den andre. Spørsmålet blander også norsk og engelsk.
- IBE430-2, vanskelig: spørsmålet viser til «definisjonen i spørsmål 6», som er en oppgave i forelesningen. Studenten har ikke den sammenhengen.

**Merknader som ikke underkjenner:**
- **«Tim» og «Tom»:** quizen kaller lagerarbeideren i SSB «Tim», mens sammendraget sier «Tom». Kilden er selv inkonsistent, fordi lærebokteksten sier Tim og lysbildene Tom. Lysbilde 32 lar også lagerarbeideren lage rekvisisjonen, mens boka sier lagersjef David, som quizen følger.
- **«A» og «A*»:** AIKI100-quizen spør hva best-først med heuristikk «ofte blir kalla», og svaret er «A». Det stemmer med fagterminologien, men er lett å forveksle med A*.
- **Upresis formulering:** ett spørsmål sier at heuristikken i A* må være «mindre enn» reell kostnad. Det riktige er «ikke større enn», og vanskelig-quizen formulerer det slik.
- **Blandet språk:** ett alternativ i IBE430-2 står på engelsk, fordi det er sitert fra boka.

**Konklusjon:** appen holder kvaliteten og tidsfristen også på ekte forelesningsnotater fra andre fag. Ingen endring i prompt, modell eller `effort`.
