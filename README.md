# G82 — Pusher 30

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

## Hva appen gjør

FåreQuiz lager flervalgsquizer fra dine egne notater. Den er laget for studenter som vil øve på pensum fra forelesningsnotatene sine.

- **Notater:** Du samler notatene i emner og laster dem opp som PDF, DOCX, TXT, PPTX eller bilde (JPG eller PNG), én og én eller mange i en ZIP-fil.
- **Quiz:** Du velger nivå (lett, middels eller vanskelig) og 5–30 spørsmål, og KI lager quizen. Du kan ta en pause og fortsette der du slapp, også på mobilen.
- **Feilbank:** Spørsmål du svarer feil på, havner i en feilbank. Der øver du per notat eller for et helt emne til de er lært.
- **Dekningsgrad:** Du ser hvor godt du dekker hvert notat og emne, og historikken for hvert notat.
- **Sammendrag:** KI lager et sammendrag og en begrepsliste for hvert notat.
- **Melde feil:** Et spørsmål med feil fasit kan meldes, og da teller det ikke lenger.
- **Merking:** Alt KI har laget, er merket med modellen som laget det.

<img src="docs/skjermbilder/notatside-pc.png" alt="Notatsiden på PC med dekningsgrad, Øv på feil og sammendrag" width="620"> <img src="docs/skjermbilder/quiz-mobil.png" alt="Et quizspørsmål på mobil" width="190">

Skjermbildene er tatt i testmodus med testbrukeren.

## Hva som trengs

- git
- Python 3.14
- [uv](https://docs.astral.sh/uv/), eller pip

Med uv trenger du ikke installere Python selv. `uv sync` henter Python 3.14 hvis den mangler.

## Kom i gang

Klon repoet og gå inn i mappa:

    git clone https://github.com/IBE160-2026/G82-bull-knold-skjerven.git
    cd G82-bull-knold-skjerven

Kjør resten av kommandoene i denne mappa.

På Windows kan kloningen stoppe med «Filename too long» hvis mappa du kloner til, har en lang sti, fordi noen filer i repoet har lange navn. Klon da til en kortere sti, for eksempel `C:\kode`, eller kjør `git config --global core.longpaths true` og klon på nytt.

**Med uv:**

    uv sync
    uv run python manage.py migrate
    uv run python manage.py seed_testdata
    uv run python manage.py runserver

**Med pip:** lag og aktiver et virtuelt miljø først.

    py -3.14 -m venv .venv          # Windows
    .venv\Scripts\activate          # Windows
    python3.14 -m venv .venv        # macOS og Linux
    source .venv/bin/activate       # macOS og Linux
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed_testdata
    python manage.py runserver

Nekter PowerShell å kjøre `.venv\Scripts\activate`, kjører du `Set-ExecutionPolicy -Scope Process RemoteSigned` først.

Åpne så `http://127.0.0.1:8000/` i nettleseren.

## Testbruker

`seed_testdata` lager en testbruker med emnet «Webutvikling», tre notater fra `testdokumenter/`, quizer på alle tre nivåer, leverte forsøk, en feilbank med lærte og ikke lærte spørsmål og et påbegynt forsøk.

Logg inn med:

- E-post: `sensor@farequiz.no`
- Passord: `sensor123`

E-posten og passordet står også på innloggingssiden i testmodus. Kommandoen kjører alltid i testmodus og kaller ikke KI-tjenesten. Du kan kjøre den flere ganger. Da slettes testbrukerens emner, og dataene lages på nytt.

Vil du prøve opplasting selv, kan du bruke filene i `testdokumenter/`.

## Testmodus

Testmodus er på når `ANTHROPIC_API_KEY` er tom, slik den er uten `.env`, eller når `TESTMODUS=1`. Da kalles ikke KI-tjenesten, og du trenger ingen API-nøkkel. Banneret øverst på alle sider viser dette:

> Testmodus: quizene bruker mock-svar, ingen KI kalles.

Det betyr at quizene hentes fra forhåndslagrede svar i `ki/mock/`, laget av KI fra de fem filene i `testdokumenter/`. Laster du opp en egen fil som ikke er et testdokument, får du quizen fra et standard testdokument, og quizsiden har en merknad om det.

I testmodus venter steget «Lager spørsmål» i 10 sekunder, så ventesiden oppfører seg som med ekte modell. Sett `TESTMODUS_FORSINKELSE=0` i `.env` for å slå det av. Testene og `seed_testdata` venter aldri.

## Ekte modell

For å lage quizer med ekte KI trenger du en API-nøkkel fra Anthropic.

1. Kopier `.env.example` til `.env`:

       copy .env.example .env          # Windows
       cp .env.example .env            # macOS og Linux

2. Åpne `.env`, legg inn nøkkelen i `ANTHROPIC_API_KEY` og sett `TESTMODUS=0`.
3. Standardmodellen er `claude-sonnet-5-5`. Vil du bruke en annen modell, bytter du `KI_MODELL`.
4. Start `runserver` på nytt. Banneret er borte når testmodus er av.

`.env` er ignorert av git. Ikke commit den.

## Mobil på samme nett

Du kan åpne appen på mobilen hvis den er på samme nett som maskinen. Dette er ikke hosting, appen kjører fortsatt bare på maskinen din. Bruk det bare på et nett du stoler på, fordi `DEBUG=True` viser feilsider med detaljer.

1. Finn maskinens IP-adresse, for eksempel med `ipconfig` på Windows, `ipconfig getifaddr en0` på macOS eller `hostname -I` på Linux.
2. Legg den til i `ALLOWED_HOSTS` i `.env`, for eksempel `ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.23`. Har du ikke `.env`, kopierer du `.env.example` som over.
3. Start serveren slik at den svarer på nettet:

       uv run python manage.py runserver 0.0.0.0:8000     # med uv
       python manage.py runserver 0.0.0.0:8000            # med pip

4. Åpne `http://192.168.1.23:8000/` på mobilen, med din egen IP-adresse.

Brannmuren kan spørre om tilgang første gang.

## Kjøre testene

    uv run python manage.py test            # 918 tester, under ett minutt
    uv run ruff check .                     # linter
    uv run ruff format --check .            # formatering

Med pip bruker du `python manage.py test`. Ruff er bare med i uv-oppsettet.

Testene dekker modellene, tjenestene i `studier/services/`, sidene og skjemaene, KI-adapteren med mock-svar og at denne README-en stemmer med koden (`farequiz/tests_readme.py`). De kaller aldri KI.

Nettlesertestene med axe (universell utforming, 74 tester) trenger Chromium. Installer den én gang og kjør testene slik:

    uv run playwright install chromium      # på Linux: --with-deps chromium
    uv run python manage.py test --tag nettleser

GitHub Actions kjører alt dette, og i tillegg `seed_testdata` på en tom database, for hver push og pull request (`.github/workflows/test.yml`).

## Mappestruktur

| Mappe | Innhold |
|---|---|
| `farequiz/` | Django-prosjektet: innstillinger, URL-er og tester som gjelder hele appen (axe, maler, README) |
| `kontoer/` | Konto, innlogging, vilkår, personvernerklæring, endre passord og slette konto |
| `studier/` | Emner, notater, quizer, økter, feilbank, dekningsgrad og sammendrag. Logikken ligger i `services/`, testene i `tests/` |
| `ki/` | KI-adapteren: leser filen, kaller modellen, sjekker svaret og har mock-svarene for testmodus (`ki/mock/`). Kjenner ikke databasen |
| `templates/`, `static/` | HTML-maler, CSS (Tailwind) og JavaScript (HTMX) |
| `testdokumenter/` | Fem testdokumenter som gruppa har skrevet selv (CC BY 4.0, se `KILDER.md`) |
| `scripts/` | Bygge CSS, lage testdokumentene og teste med ekte modell på egne notater |
| `docs/skjermbilder/` | Skjermbildene i denne README-en |
| `_bmad-output/planning-artifacts/` | Planleggingen: product brief, PRD, UX, arkitektur, epics og endringsforslag |
| `_bmad-output/implementation-artifacts/` | En spec per story, sprint-status, testrapporter og utsatt arbeid |
| `.logs/` | Sesjonslogg fra hver KI-økt, én mappe per person, med åpne punkter i `issues.md` |
| `_bmad/`, `.claude/` | BMAD-metoden og Claude Code-skillene vi brukte, blant annet `sesjonslogg` |

## Prosess og KI-bruk

Appen er bygget med Claude Code og [BMAD-metoden](https://github.com/bmad-code-org/BMAD-METHOD). Vi har ikke skrevet koden selv. Jobben vår har vært å bestemme hva som skal lages, styre KI-en gjennom planen og kontrollere det den lager.

### Fra plan til kode

| Steg | Dokument | Dato |
|---|---|---|
| Product brief, faglærers tilbakemelding og tre individuelle versjoner | [briefs/](_bmad-output/planning-artifacts/briefs/brief-G82-bull-knold-skjerven-2026-09-16/) | 16.09–28.10 |
| PRD med krav (FR, NFR) og suksessmål, faglærers tilbakemelding | [prd.md](_bmad-output/planning-artifacts/prds/prd-G82-bull-knold-skjerven-2026-11-11/prd.md), [tilbakemelding-prd.md](_bmad-output/planning-artifacts/prds/prd-G82-bull-knold-skjerven-2026-11-11/tilbakemelding-prd.md) | 11.11 |
| UX: design, opplevelse, wireframes og klikkbar prototype | [ux-designs/…-2026-11-11/](_bmad-output/planning-artifacts/ux-designs/ux-G82-bull-knold-skjerven-2026-11-11/) | 11.–14.11 |
| Arkitektur med avgjørelser (AD-1 og videre) og reviews | [ARCHITECTURE-SPINE.md](_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md) | 15.11 |
| Epics og stories | [epics-christian.md](_bmad-output/planning-artifacts/epics-christian.md) (gruppas felles epics, skrevet av Christian) | 16.11 |
| En spec per story: mål, grensetilfeller, oppgaver og review-funn | [implementation-artifacts/spec-*.md](_bmad-output/implementation-artifacts/), [sprint-status.yaml](_bmad-output/implementation-artifacts/sprint-status.yaml) | 20.11–6.12 |
| Endringer i planen underveis | [sprint-change-proposal-*.md](_bmad-output/planning-artifacts/) (23.11, 25.11, 30.11) | 23.–30.11 |
| Kvalitetssikring | [sluttkontroll-6-3.md](_bmad-output/implementation-artifacts/sluttkontroll-6-3.md), [ki-kvalitet-6-4.md](_bmad-output/implementation-artifacts/ki-kvalitet-6-4.md), [manuell-test/](_bmad-output/implementation-artifacts/manuell-test/), [designlokke/](_bmad-output/implementation-artifacts/designlokke/), [brukertest-6-5.md](_bmad-output/implementation-artifacts/brukertest-6-5.md), [deferred-work.md](_bmad-output/implementation-artifacts/deferred-work.md) | 26.11–7.12 |

Kravnumrene går igjen hele veien: en spec sier hvilke FR, NFR og AD den bygger på, og commit-meldingene nevner storyen eller kravet (for eksempel «Story 4.3» eller «FR-35»).

### Slik brukte vi KI

- **Planlegging:** BMAD-skillene i Claude Code (`bmad-product-brief`, `bmad-prd`, `bmad-ux`, `bmad-architecture`, `bmad-create-epics-and-stories`) stilte spørsmål og skrev utkast. Gruppa tok avgjørelsene i møter, og de står i dokumentene med dato.
- **Implementering:** `bmad-build` tok én story om gangen: spec, kode og tester, så review i tre lag (Blind Hunter, Edge Case Hunter og Verification Gap). Funnene ble sortert og rettet før commit. Review-funnene står nederst i hver spec, og det som ble utsatt, står i `deferred-work.md`.
- **Sporing:** Hver KI-økt er logget i `.logs/<person>/` med det vi ba om (Oppgave), planen, resultatet med commits og åpne punkter. Promptene er gjengitt med egne ord i «Oppgave», ikke ordrett.

### Eksempler på at vi styrte og rettet KI-en

1. **Valg mellom to KI-designforslag.** Vi hadde to UX-forslag laget med KI: Martins design med klikkbar prototype og Christians versjon. Gruppa valgte Martins design 23.11, og arkitekturen og epics ble skrevet om etter det. Christians forslag er arkivert. Se [sprint-change-proposal-2026-11-23.md](_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-23.md) og PR #3.
2. **Feil fasit fra KI.** Faglærer påpekte at KI kan lage spørsmål med feil fasit, og at studenten da står fast. Vi la til «Meld som feil» (FR-31). Se [sprint-change-proposal-2026-11-25-fr31.md](_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-25-fr31.md).
3. **Manuell test av KI-koden.** 29.11 testet vi appen hver for oss og fant feil og uklarheter (MAG-, MAR- og CHR-funn i [manuell-test/](_bmad-output/implementation-artifacts/manuell-test/)). Et gruppemøte avgjorde D1–D6. PRD-en og arkitekturen ble endret før koden: [sprint-change-proposal-2026-11-30-d2-d3-d5.md](_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-30-d2-d3-d5.md).
4. **Kontrast.** Feilfargen KI hadde valgt (`#A34420`), ga 4,14:1 mot bakgrunnen, under kravet på 4,5:1 i WCAG. Den ble byttet til `#963D1C` (commit `44c560e`, [sluttkontroll-6-3.md](_bmad-output/implementation-artifacts/sluttkontroll-6-3.md)).
5. **Quizer med 30 spørsmål feilet.** Den første prompten ga formatfeil med 30 spørsmål. Vi ba modellen om noen ekstra spørsmål og kuttet til valgt antall (`PROMPT_VERSJON` 2, commit `93128d0`). Etter det besto alle kallene. Vi vurderte 150 spørsmål manuelt, og 149 var gode. Se [ki-kvalitet-6-4.md](_bmad-output/implementation-artifacts/ki-kvalitet-6-4.md).
6. **Personvernerklæringen lovet for mye.** KI skrev at brukeren kunne slette kontoen, få varsel på e-post og at loggene ble slettet etter 30 dager. v1 gjorde ingenting av dette, så teksten ble rettet (`48fcd86` og `6897ef2`).

### Hvordan arbeidet fordelte seg i tid

Vi var for sene med å begynne på koden, og mye ble gjort på kort tid. Det viser historikken, og vi sier det rett ut:

| Periode | Commits | Hva |
|---|---|---|
| 7.09–31.10 | 23 | Product brief, faglærers tilbakemelding og individuelle versjoner |
| 1.–19.11 | 65 | PRD, UX, arkitektur og epics |
| 20.–30.11 | 243 | Epic 1–5, manuell test, retting og epic 7 |
| 1.–7.12 | 58 | Kvalitetssikring, retting og nye funksjoner |

- **Lang planlegging, kort implementering:** Planleggingen tok over to måneder. Den første koden kom 20.11, epic 1–5 var bygget 26.11, og epic 7 kom 30.11.
- **Funksjoner uten review fra gruppa:** 6.12 la Magnus inn ZIP-opplasting og sju nye funksjoner på én dag, rett på `main`. KI gjorde review i tre lag, men ingen av de andre i gruppa så over koden. Funksjonene ble testet med mock-svar samme dag og med ekte modell 7.12 (avsnitt 8 i [ki-kvalitet-6-4.md](_bmad-output/implementation-artifacts/ki-kvalitet-6-4.md)).
- **Pull requests:** Til og med 29.11 gikk arbeidet gjennom pull requests (18 stykker). Etter det committet vi rett på `main` for å rekke mer.
- **Åpne punkter:** Vi brukte ikke GitHub Issues. Åpne punkter står i `.logs/<person>/issues.md` og `deferred-work.md`.
- **Fordeling mellom oss:** Commit-tallene sier lite om hvem som gjorde hva, fordi vi ofte satt sammen. En del av loggene i `.logs/magnusgjerstad/` er derfor committet fra Martins maskin.

## Kjente begrensninger

Dette er bevisst holdt utenfor v1 (PRD-en, avsnitt 7.2) eller kjent og ikke rettet (`deferred-work.md`):

- **Lokal kjøring:** Appen er ikke hostet og har ingen bruksgrense for KI-kall.
- **Konto:** Det finnes ikke «glemt passord», og ingen grense på gjentatte passordforsøk.
- **Generering:** Den stopper hvis du lukker fanen, fordi det ikke er noen bakgrunnsjobb.
- **Filer:** Bilder inne i en PPTX og tekst i tabeller og topptekster i DOCX kommer ikke med.
- **Nytt emne:** Du kan ikke laste opp filer i samme steg som du lager emnet.
- **CSS:** Endringer i CSS krever Tailwind-binæren (`scripts/bygg-css.sh`). Den ferdige `app.css` er committet, så appen kjører uten.
- **Fra product brief:** Kurs-FAQ-chatboten var et strekkmål i den første briefen og ble tatt ut av v1.

## For gruppa

Mock-svarene i `ki/mock/` er laget av appen selv med ekte modell (`claude-sonnet-5-5`, `PROMPT_VERSJON` 2). De lages på nytt slik:

    uv run python manage.py lag_mocksvar

Kommandoen nekter å kjøre i testmodus, så sett `ANTHROPIC_API_KEY` og `TESTMODUS=0` i `.env` først. Den skriver `ki/mock/` (filene og `manifest.json`), som så committes. Det er 30 spørsmål per dokument og nivå, og appen bruker de første N. Kjør den på nytt når et testdokument, prompten eller `PROMPT_VERSJON` endres.

KI-kvaliteten og genereringstiden (story 6.4) måles med `uv run python manage.py maal_ki_kvalitet`. Den krever nøkkel og testmodus av som `lag_mocksvar`, koster API-kall og skriver en rapport for manuell vurdering i `_bmad-output/implementation-artifacts/ki-kvalitet/` (se `ki-kvalitet-6-4.md`). Egne notater testes med `uv run python scripts/test_ekte_modell.py ut.json notat.pdf`.

Når du endrer avhengigheter, oppdaterer du `requirements.txt` slik. CI feiler hvis den ikke er i takt med `uv.lock`.

    uv export --no-hashes --frozen --no-dev -o requirements.txt

## Medlemmer

- Christian R Bull
- Martin Skjerven
- Magnus Gjerstad
