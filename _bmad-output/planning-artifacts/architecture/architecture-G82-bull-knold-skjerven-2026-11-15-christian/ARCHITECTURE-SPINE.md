---
name: 'FåreQuiz v1'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'Lagdelt Django-monolitt med tjenestelag (views → services → modeller; ki som isolert adapter)'
scope: 'Hele FåreQuiz v1: konto, emner, opplasting, generering, quiz, feilbank, progresjon, testmodus og lokal kjøring'
status: final
created: '2026-11-15'
updated: '2026-12-06'
author: Christian
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-24, FR-25, FR-26, FR-27, FR-28, FR-29, FR-30, FR-31, FR-32, FR-33, FR-34, FR-36, FR-37, FR-38, NFR-1, NFR-2, NFR-3, NFR-4, NFR-5, NFR-6, NFR-7, NFR-8, NFR-9]
sources:
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/prd.md
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/addendum.md
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/tilbakemelding-prd.md
  - ../../ux-designs/ux-G82-bull-knold-skjerven-2026-11-11/EXPERIENCE.md
  - ../../ux-designs/ux-G82-bull-knold-skjerven-2026-11-11/DESIGN.md
  - ../../sprint-change-proposal-2026-11-23.md
  - ../../sprint-change-proposal-2026-11-25-fr31.md
  - ../../sprint-change-proposal-2026-11-30-d2-d3-d5.md
  - ../../../implementation-artifacts/manuell-test/test_feedback_samlet.md
  - ../../../implementation-artifacts/spec-slette-notat.md
  - ../../../implementation-artifacts/spec-zip-opplasting.md
  - ../../../implementation-artifacts/spec-slette-en-quiz.md
  - ../../../implementation-artifacts/spec-sammendrag-og-begrepsliste.md
  - ../../../implementation-artifacts/spec-endre-passord-og-slette-konto.md
companions: []
---

# Arkitektur-spine – FåreQuiz v1

Christians individuelle versjon, laget med `bmad-architecture` på grunnlag av PRD-en og Christians UX-versjon (15.11). **Endret 23.11:** UX-kilden er Martins design (ux-G82-bull-knold-skjerven-2026-11-11), som gruppa valgte som felles UX. Endringene er AD-8 (personvernerklæringen er offentlig), AD-13 (JavaScript-forbedringer), den nye AD-23 og konvensjonene for URL-er og CSS, se [sprint-change-proposal-2026-11-23.md](../../sprint-change-proposal-2026-11-23.md). **Endret 25.11:** FR-31 (melde et spørsmål som feil) er lagt inn i AD-1, AD-2, AD-3, AD-4, AD-16 og URL-konvensjonen, se [sprint-change-proposal-2026-11-25-fr31.md](../../sprint-change-proposal-2026-11-25-fr31.md). **Endret 29.11:** Beslutningene fra gruppemøtet etter den manuelle testen, se [test_feedback_samlet.md](../../../implementation-artifacts/manuell-test/test_feedback_samlet.md):
- **Øving for et helt emne (D2):** AD-1, AD-6, AD-8 og AD-16.
- **Ny regel for dekningsgraden (D3):** AD-4.
- **Navn på notater (D5, MAG-06):** AD-1 og AD-14.
- **Forsinkelse i testmodus (D6):** AD-12.
- **«Fortsett» og telleren på «Øv på feil» (D4):** AD-16.

PRD-en er oppdatert tilsvarende 30.11 (FR-22–FR-25 og den nye FR-32), se [sprint-change-proposal-2026-11-30-d2-d3-d5.md](../../sprint-change-proposal-2026-11-30-d2-d3-d5.md).

**Endret 3.12:** Et notat kan slettes alene (FR-10 er tilbake i PRD-en, tilbakemelding fra Magnus). Det endrer AD-1, AD-3, AD-14, AD-16 og URL-konvensjonen, se [spec-slette-notat.md](../../../implementation-artifacts/spec-slette-notat.md).

**Endret 6.12:** Flere notater kan lastes opp som én ZIP-fil, med én quiz per notat (ny FR-33, tilbakemelding fra Magnus). Grensen per fil er 50 MB (FR-8), og en PDF over 20 MB sendes som tekst (FR-9). Det endrer AD-9, AD-11, AD-14, datamodellen, URL-konvensjonen og stacken, se [spec-zip-opplasting.md](../../../implementation-artifacts/spec-zip-opplasting.md).

**Endret 6.12 (quiz):** En enkelt quiz kan slettes (ny FR-34, tilbakemelding fra Magnus). Det endrer AD-1, AD-3, AD-14, AD-16 og URL-konvensjonen, se [spec-slette-en-quiz.md](../../../implementation-artifacts/spec-slette-en-quiz.md).

**Endret 6.12 (sammendrag):** Hvert notat får et sammendrag og en begrepsliste laget av KI (ny FR-36, tilbakemelding fra Magnus). Det endrer AD-1, AD-9, AD-10, AD-11, AD-12, AD-14, datamodellen og URL-konvensjonen, se [spec-sammendrag-og-begrepsliste.md](../../../implementation-artifacts/spec-sammendrag-og-begrepsliste.md).

**Endret 6.12 (PPTX og bilder):** Et notat kan også være en PPTX-fil eller et bilde (JPG eller PNG), også i en ZIP (FR-8 og FR-9, tilbakemelding fra Magnus). Det endrer AD-11, AD-12, AD-14 og stacken, se [spec-pptx-og-bilder.md](../../../implementation-artifacts/spec-pptx-og-bilder.md).

**Endret 6.12 (konto):** En bruker kan endre passordet sitt og slette kontoen sin på kontosiden (nye FR-37 og FR-38, tilbakemelding fra Magnus). Det endrer AD-1, AD-8, AD-14, AD-15, AD-23 og URL-konvensjonen, se [spec-endre-passord-og-slette-konto.md](../../../implementation-artifacts/spec-endre-passord-og-slette-konto.md).

## Designparadigme

Lagdelt Django-monolitt med tjenestelag. Avhengigheter går bare nedover. `ki` importerer aldri fra `studier` eller `kontoer`.

| Lag | Hvor | Ansvar |
| --- | --- | --- |
| Views og maler | `kontoer/views.py`, `studier/views.py`, `templates/` | HTTP, skjemaer, HTMX-fragmenter. Ingen domeneregler. |
| Tjenester | `studier/services/` | Domeneregler og alle skrivinger listet i AD-1. |
| Tilgang | `studier/tilgang.py` | Eierfiltrering (AD-8). |
| Modeller | `kontoer/models.py`, `studier/models.py` | Data og constraints. |
| KI-adapter | `ki/` | Fil → sjekket quizutkast eller sammendrag. Kjenner ikke databasen. |

```mermaid
flowchart TD
  V[views + maler] --> T[studier.tilgang]
  V --> S[studier.services]
  CMD[management-kommandoer] --> S
  S --> M[modeller]
  T --> M
  S --> K[ki]
  K --> A[(Anthropic API)]
  K --> MOCK[(ki/mock)]
```

## Invarianter og regler

### AD-1 – Domeneskrivinger bor i tjenestelaget

- **Binds:** FR-6–FR-8, FR-10, FR-12–FR-23, FR-28, FR-31, FR-34, FR-38
- **Prevents:** At views, skjemaer og seed hver får sin egen versjon av reglene.
- **Rule:** Bare funksjoner i `studier/services/` oppretter, endrer eller sletter `Notat` (via `last_opp`, `navn` via `services.notater.gi_nytt_navn`, og sletting via `services.sletting.slett_notat` og `services.emner.slett_emne`, AD-14), `Quiz` (sletting også via `services.sletting.slett_quiz`), `Okt`, `Svar`, `Feilbankrad`, `Genereringsjobb`, `Sammendrag` (bare `services.sammendrag`, og raden lages av `last_opp`, endret 6.12), filer på disk, `Bruker.vilkar_godtatt` og `Sporsmal.meldt_tidspunkt`. `Bruker` slettes bare med `services.sletting.slett_bruker` (FR-38, endret 6.12). Passordet lagres av Djangos skjemaer, ved registrering og med `PasswordChangeForm` på kontosiden (FR-37). Views og management-kommandoer kaller tjenestene. Bare `Emne` (opprette, gi nytt navn) kan lagres rett fra et skjema. Skjemaet får `eier` i konstruktøren og sjekker selv at navnet er unikt hos eieren, uten å skille mellom store og små bokstaver.
- **Meldte spørsmål (FR-31):** Bare `services.sporsmal.meld_sporsmal(sporsmal)` skriver `meldt_tidspunkt`, og meldingen kan ikke angres. `Sporsmal.objects.ikke_meldt()` er eneste filter for meldte spørsmål og brukes i `apne_rader`, innholdet i nye økter (AD-16) og `services.dekningsgrad` (AD-4).

### AD-2 – Én funksjon registrerer et svar mot feilbanken

- **Binds:** FR-19, FR-21, FR-22, FR-23, FR-31
- **Prevents:** Ulik telling av «to riktige på rad» og ulik telling av hva som skjedde i en økt.
- **Rule:** `registrer_svar(sporsmal, riktig) -> Hendelse` er eneste vei til `Feilbankrad`. `Hendelse` ∈ {`lagt_i`, `nullstilt`, `opp`, `laert`, `ingen`}.
  - Feil svar: oppretter raden med `get_or_create` (`lagt_i`), eller åpner en lært rad på nytt og nullstiller telleren (`nullstilt`).
  - Riktig svar på et spørsmål i feilbanken: telleren øker med 1 (`opp`). Ved 2 settes `laert_tidspunkt` (`laert`).
  - Ellers: `ingen`.
  - Et meldt spørsmål (`meldt_tidspunkt` satt) gir alltid `ingen`, og raden endres ikke.

  Kalles bare fra `lever_okt` (AD-18). Hendelsen lagres på `Svar.hendelse`. Resultatsidene leser hendelsene og regner dem aldri ut på nytt.

### AD-3 – Feilbankrader slettes aldri, de merkes som lært

- **Binds:** FR-10, FR-21, FR-23, FR-24, FR-31, FR-34
- **Prevents:** At én utvikler sletter rader ved «lært» mens en annen trenger dem til fasit og dekningsgrad.
- **Rule:** Høyst én `Feilbankrad` per `Sporsmal` (unik). «I feilbanken» betyr `laert_tidspunkt IS NULL`. Rader forsvinner bare når emnet, notatet eller quizen slettes (AD-14, endret 3.12 og 6.12). Et meldt spørsmål er ikke i feilbanken, uansett raden, og raden slettes ikke.

### AD-4 – Dekningsgrad regnes ut, lagres aldri

- **Binds:** FR-24, FR-25, FR-31
- **Prevents:** En lagret verdi som blir utdatert, og ulike definisjoner av «dekket».
- **Rule:** `services.dekningsgrad` er eneste implementasjon.
  - Et spørsmål er **dekket** når det har minst ett riktig `Svar` i en levert `Okt` (begge typer) og ingen åpen `Feilbankrad`.
  - **Meldte spørsmål** telles verken som dekket eller i nevneren. Et nivå der alle spørsmålene er meldt, teller som et nivå uten quiz.
  - **Gjort nivå (endret 29.11):** Et nivå er gjort når minst ett spørsmål på nivået, som ikke er meldt, har et `Svar` i en levert `Okt`. Nivåer som ikke er gjort, trekker ikke ned. Innenfor et gjort nivå er nevneren fortsatt alle ikke-meldte spørsmål i notatets quizer på nivået.
  - **Notat:** vektet snitt over de gjorte nivåene, med vektene fra FR-24 (lett 0,2, middels 0,3, vanskelig 0,5) delt på summen av vektene for de gjorte nivåene. Eksempel: lett 0 %, middels 20 %, vanskelig ikke gjort gir (0,2 × 0 + 0,3 × 0,20) / 0,5 = 12 %. Har notatet ingen gjorte nivåer, har det ingen dekningsgrad.
  - **Emne:** snittet av notatene som har minst ett gjort nivå. Har ingen notater et gjort nivå, vises ingen dekningsgrad.

  Regnes som et tall mellom 0 og 1 uten avrunding, og avrundes til hele prosent bare i malen.

### AD-5 – Spørsmål har identitet per quiz

- **Binds:** FR-16, FR-21, FR-24
- **Prevents:** At spørsmål med lik tekst slås sammen, og at feilbank og dekningsgrad får ulik nevner.
- **Rule:** Et `Sporsmal` hører til én `Quiz` og identifiseres bare av sin ID. Lik tekst i to quizer er to spørsmål.

### AD-6 – Forsøk og øvingsøkt er én modell, `Okt`

- **Binds:** FR-17, FR-18, FR-20, FR-22, FR-26
- **Prevents:** To leveringsløp, og to veier til eieren.
- **Rule:**
  - **Felter:** `type` ∈ {`forsok`, `oving`}, `status` ∈ {`pabegynt`, `levert`}, `opprettet`, `sist_endret`, `levert_tidspunkt`, `poengsum` og `antall` (satt ved levering).
  - **Emne, notat og quiz (endret 29.11):**
    - `Okt.emne` er alltid satt.
    - `Okt.notat` er satt for `forsok` og for øving på ett notat, og tom bare for øving på hele emnet. Når `notat` er satt, er `emne` lik `notat.emne`. Det sikres i `start_eller_fortsett_okt`, som er eneste sted som oppretter `Okt`.
    - `Okt.quiz` er satt hvis og bare hvis `type=forsok`.
    - `CheckConstraint`: `quiz` satt ⇔ `type=forsok`, og `notat` tom ⇒ `type=oving`.
  - **Omfanget av en øving:** notatet når `notat` er satt, ellers emnet. Kode som trenger det en økt hører til, bruker omfanget og aldri `okt.notat` direkte. Det gjelder brødsmuler, «Tilbake til …», kortene under «Fortsett der du slapp» og sidetitler, siden `okt.notat` kan være tom.
  - **Påbegynte økter:** Høyst én påbegynt `forsok` per quiz, høyst én påbegynt `oving` per notat, og høyst én påbegynt `oving` per emne med tom `notat`. Alle tre er betingede `UniqueConstraint`. Økten startes med POST via `start_eller_fortsett_okt(quiz | notat | emne)`, som henter den påbegynte økten hvis den finnes.
  - **Historikk:** `type=forsok`, `status=levert`, sortert på `levert_tidspunkt`. «Fortsett der du slapp» viser påbegynte økter sortert på `sist_endret`.

### AD-7 – Svar peker på alternativ-ID, aldri på posisjon

- **Binds:** FR-17, FR-18, FR-22
- **Prevents:** Feil svar etter stokking.
- **Rule:**
  - **Fasit:** `Alternativ.er_riktig`, med nøyaktig ett riktig alternativ per spørsmål (sikres når quizen lagres).
  - **Svar:** `Svar` har `okt`, `sporsmal`, `alternativ` og `hendelse`, med `UniqueConstraint(okt, sporsmal)`.
  - **Posisjon:** Posisjonen (`nr`, 1-basert) brukes bare til navigering og slås opp via `Okt.innhold` (AD-16). Svar lagres eller sammenlignes aldri via posisjon eller bokstav.

### AD-8 – Alle ID-er fra forespørselen går gjennom eierhjelperen

- **Binds:** FR-3, NFR-2
- **Prevents:** Et IDOR-hull fra én glemt eiersjekk.
- **Rule:**
  - **Hjelpere:** `studier/tilgang.py` har `hent_egen(modell, pk, bruker)` og `egne(modell, bruker)`. Begge gir `Http404` for andres data.
  - **Veien til eieren:** står bare her: `emne__eier` for `Okt` (endret 29.11, fordi `notat` kan være tom), `okt__emne__eier` for `Svar`, og tilsvarende for de andre modellene.
  - **Alle ID-er:** ID-er fra URL, GET og POST løses med hjelperne, eller valideres mot et objekt som allerede er hentet med dem. Querysets i skjemaer bygges med `egne`. Et rått oppslag på pk i views er forbudt.
  - **Innlogging:** håndheves med `LoginRequiredMiddleware`. Bare innlogging, registrering og personvernerklæringen (S15) har `@login_not_required`. Vilkårene håndheves i tillegg av AD-23.
  - **Kontosiden (endret 6.12, FR-37, FR-38):** `/konto/`, `/konto/passord/` og `/konto/slett/` har ingen ID og gjelder alltid `request.user`.
  - **Originalfiler:** serveres aldri over HTTP. Det finnes ingen URL-rute til `MEDIA_ROOT`.

### AD-9 – Generering er en stegvis HTMX-kjede med en jobbrad

- **Binds:** FR-12–FR-15, FR-33, FR-36
- **Prevents:** Doble KI-kall ved ny innlasting av siden, to quizer fra én jobb, og jobber som henger.
- **Rule:**
  - **Jobben:** `Genereringsjobb` har `notat`, `zipopplasting` (valgfri, endret 6.12), `vanskelighetsgrad`, `antall`, `startet`, `status`, `runde` (1 eller 2), `i_gang`, `feilkode`, `raatt_svar`, `forhandslagret`, `modell` og `prompt_versjon`.
  - **Aktiv jobb:** `services.generering.aktiv_jobb(notat)` er eneste definisjon. Den gjelder status som ikke er `ferdig` eller `feilet`. En jobb som har stått i over 120 s, settes til `feilet`/`timeout` når den leses.
  - **Opprettelse:** «Lag quiz» og «Prøv igjen» oppretter en ny jobb bare hvis det ikke finnes en aktiv jobb.
  - **Ett steg om gangen:** Hvert kall på `/jobber/<id>/steg/` tar jobben med `filter(pk, status=S, i_gang=False).update(i_gang=True)`. Endres 0 rader, returneres bare gjeldende fragment, som spør igjen.
  - **Stegene:** `leser` validerer filen. `lager` leser filen på nytt og kaller `generer`. `sjekker` kjører `sjekk` og lagrer quizen. Filinnholdet lagres aldri på jobben eller i sesjonen.
  - **Én quiz per jobb:** `Quiz.jobb` er en `OneToOneField`.
  - **Når notatet er borte:** Mangler jobben eller notatet, returneres et sluttfragment, ikke 404.
  - **ZIP-opplasting (endret 6.12, FR-33):** `services.zip.last_opp_zip` lager notatene med `last_opp` og én jobb per notat med `opprett_jobb(..., zipopplasting=...)`, i én transaksjon og uten KI-kall (AD-19). Disse jobbene starter i status `venter`, som regnes som aktiv, men ikke får timeout. Steget `venter` → `leser` setter `startet` på nytt, så fristen på 120 s gjelder hver jobb fra den får tur. Fremdriftssiden `/zip/<id>/` (S8b) driver jobbene én om gangen via `/zip/<id>/steg/`, som kaller `kjor_steg` på gjeldende jobb: en jobb som alt er i gang, ellers den første som venter. «Prøv igjen» lager en ny ventende jobb for notatet, men bare når notatets siste jobb i ZIP-en har feilet. Gir `opprett_jobb` en aktiv jobb som ikke hører til ZIP-en (startet fra S7), sendes brukeren til S8 for den. Ingen bakgrunnsarbeider.
  - **Køen drives bare av S8b:** Har notatet en aktiv jobb fra en ZIP, går «Lag quiz» og lenken «Se fremdriften» på S7 til S8b (`/zip/<id>/`), ikke til S8, så S8 aldri driver en ZIP-jobb mens S8b driver en annen. Forlates S8b, stopper køen. Ventende jobber får ikke timeout og fortsetter når S8b åpnes igjen. En jobb som var i gang, får timeout etter 120 s som før, og kan prøves igjen.
  - **Sammendraget (endret 6.12, FR-36):** `Sammendrag` er en egen rad med `OneToOneField` til `Notat`, ikke en `Genereringsjobb`, så «aktiv jobb» og «én quiz per jobb» fortsatt bare gjelder quizer. Feltene er `status` ∈ {`venter`, `lager`, `ferdig`, `feilet`}, `startet`, `runde`, `i_gang`, `feilkode`, `sprak`, `tekst` (avsnitt skilt med en tom linje), `begreper` (JSON `[{begrep, forklaring}]`), `modell`, `prompt_versjon` og `testmodus`. `last_opp` lager raden i `venter` i samme transaksjon som notatet, uten KI-kall. `services.sammendrag.kjor_sammendrag` gjør hele KI-kallet i ett steg: raden tas og settes til `lager` med `startet` i samme betingede oppdatering (`filter(pk, status, i_gang=False).update(i_gang=True, status=lager, startet=now)`), som committes. Så kalles `ki.oppsummer`, og resultatet lagres som `ferdig`. Krasjer prosessen under kallet, står raden i `lager` og får `timeout` etter fristen, aldri i `venter` med `i_gang`. Formatfeil i runde 1 gir én runde til. En `lager`-rad som er eldre enn 120 s, settes til `feilet`/`timeout` når den leses (`utlop`). S7 driver raden med `/notater/<id>/sammendrag/steg/`, og «Lag sammendrag» og «Prøv igjen» er POST på `/notater/<id>/sammendrag/` (setter en feilet rad tilbake til `venter`). S8b driver sammendragene i samme kø som quizene, ett KI-kall om gangen: først alle quizene (en jobb som er i gang, ellers den første som venter), så sammendragene i samme rekkefølge. Et sammendrag som henger, holder derfor aldri igjen quizene. S8b setter alle sammendrag i `lager` over fristen til `timeout` når siden åpnes. Signaturen til en rad er `jobb:status:sammendragstatus`, med `venter` og `lager` hver for seg, og quizen og sammendraget sammenlignes hver for seg. S8b går til S4 først når også sammendragene er ferdige. Et notat uten rad telles ikke i «K av L sammendrag». Er S7 og S8b åpne samtidig, kan de kjøre hvert sitt kall, men aldri to for samme rad. Et notat fra før FR-36 har ingen rad og får knappen «Lag sammendrag». Ingen bakgrunnsarbeider.
  - **Utpakkingen skjer før transaksjonen:** `last_opp_zip` leser og sjekker alle filene først. Bare lagringen av filene og radene skjer i transaksjonen, så skrivelåsen i SQLite holdes kort.

```mermaid
stateDiagram-v2
  [*] --> leser
  [*] --> venter: fra ZIP
  venter --> leser
  leser --> lager
  lager --> sjekker
  sjekker --> ferdig
  sjekker --> lager: formatfeil og runde = 1
  leser --> feilet
  lager --> feilet
  sjekker --> feilet
  ferdig --> [*]
  feilet --> [*]
```

### AD-10 – Faste feilkoder for generering

- **Binds:** FR-13, FR-15
- **Prevents:** At hver utvikler finner opp egne feiltilstander og meldinger.
- **Rule:** `feilkode` ∈ {`timeout`, `format`, `for_lite_innhold`, `for_stor`, `api_nokkel`, `api_feil`}. `ki` hever bare `KIFeil(kode)`. En fil som mangler, blir `api_feil`. Tekstene til brukeren står i `farequiz/feilmeldinger.py`. En feilet jobb lagrer ingen quiz. Sammendraget bruker de samme kodene og tekstene (`sammendrag_feilet`), unntatt `format` og `for_lite_innhold`, der teksten nevner sammendraget i stedet for quizen (endret 6.12, FR-36).

### AD-11 – KI-adapteren og kontrakten mot den [ADOPTED]

- **Binds:** FR-9, FR-12, FR-13, FR-27, FR-29, NFR-3, NFR-5, NFR-6, NFR-7
- **Prevents:** At den som lager mock-filene, den som skriver `sjekk` og den som lagrer quizen, lager hver sin form.
- **Rule:**
  - **Funksjonene i `ki`:**
    - `les_fil(sti) -> Innhold(sha256, type, data)`. PDF sendes hel. DOCX og TXT gir uttrukket tekst, med UTF-8 og cp1252 som reserve. En PDF over 20 MB (`GRENSE_PDF_HEL`) gir tekst hentet ut med pypdf. Uten tekst gir den `for_lite_innhold`, og kan den ikke leses (kryptert eller ødelagt), gir den `for_stor`, som ikke ber om et nytt forsøk (endret 6.12, FR-9). `data` er bytes bare for en PDF som sendes hel og for et bilde.
    - **PPTX og bilder (endret 6.12, FR-8, FR-9):** Fra PPTX henter `les_fil` teksten med python-pptx, lysbilde for lysbilde under overskriften «Lysbilde N»: tittel, tekstbokser (også i grupper), tabeller med cellene skilt med « | », og notatene til foredragsholderen. Bilder, diagrammer og SmartArt sendes ikke, og en figur som ikke kan leses, hoppes over. Uten tekst gir den `for_lite_innhold`. En PPTX som ikke kan leses, eller er over 500 MB utpakket, gir `format`. `ki.pptx_ok(raa)` kjører det samme uttrekket og brukes av `valider_fil`. Et bilde (JPG, også MPO fra mobilkamera der bare første bilde brukes, eller PNG) dekodes én gang, en JPEG i redusert størrelse med `draft`, snus etter EXIF, skaleres ned med Pillow til høyst 1568 px på lengste side og kodes på nytt: JPEG med kvalitet 85, eller PNG når minst én piksel er gjennomsiktig (alfakanal eller fargenøkkel). 16-bits bilder skaleres til 8 bit først. Er det over 3 MB, skaleres det ned igjen, så base64 blir høyst 4 MB. Holder det ikke ved 200 px, gir det `for_stor`, som får teksten «Bildet er for stort eller detaljert. Prøv et mindre bilde.» for et bilde. Et bilde som ikke kan leses, gir `format`. `Innhold.media_type` er da `image/jpeg` eller `image/png`, og `sha256` er av originalfila. `notat_blokk` sender bildet som `image`-blokk (base64) i både `generer` og `oppsummer`. Prompten er uendret. `ki.bilde_ok(raa)` sjekker at et bilde er JPEG eller PNG, kan dekodes og har høyst 80 millioner piksler, og brukes av `valider_fil`.
    - `generer(innhold, vanskelighetsgrad, antall, timeout) -> RaattSvar(tekst, forhandslagret, modell, prompt_versjon)`
    - `sjekk(raatt, antall) -> QuizUtkast`
    - `oppsummer(innhold, timeout) -> SammendragUtkast(sprak, avsnitt, begreper: [Begrep(begrep, forklaring)], modell, prompt_versjon, testmodus)` (endret 6.12, FR-36). Den sjekker svaret selv og hever `KIFeil("format")` for et ugyldig eller avkuttet svar. Tomme avsnitt, tomme og like begreper tas bort, og det feiler bare når ingen er igjen. Det som er over grensene (opptil 6 avsnitt og 15 begreper), kuttes, og de første beholdes. Linjeskift inni et avsnitt slås sammen. Et `sprak` som ikke er en enkel BCP 47-kode (`[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*`, høyst 35 tegn), blir `nb`. Et tekstnotat under 20 tegn gir `for_lite_innhold` før noe kall, også i testmodus.
  - **`QuizUtkast`:** `sprak` (BCP 47), `modell`, `prompt_versjon`, `forhandslagret` og `sporsmal: [{tekst, begrunnelse, alternativer: [{tekst, er_riktig}] × 3}]`.
  - **Kallet til modellen:** `generer` bruker structured outputs (`output_config.format`) med det samme skjemaet og setter `effort` eksplisitt. `oppsummer` bruker samme kall (`kall_modell`), med samme modell, `effort`, fallback og feilkoder, og sitt eget skjema `{sprak, sammendrag: [avsnitt], begreper: [{begrep, forklaring}]}`.
  - **Sjekken:** `sjekk` håndhever FR-13 og at feltene finnes, også for mock-svar.
  - **Lagring:** `Quiz` lagrer `sprak`, `modell`, `prompt_versjon` og `forhandslagret` fra utkastet. Hvert `Sporsmal` lagrer `begrunnelse`.
  - **Visning:** Malene viser modellen med `ki.visningsnavn(quiz.modell)` og bruker aldri gjeldende innstilling.
  - **Versjon:** `PROMPT_VERSJON` økes ved hver endring av prompt eller skjema. Sammendraget har sin egen `OPPSUMMERING_VERSJON` i `ki/oppsummering.py`, også låst med et fingeravtrykk i testene.

### AD-12 – Bare `ki` vet om testmodus

- **Binds:** FR-27, FR-28, NFR-3
- **Prevents:** Testmodus-sjekker spredt i koden, og ekte API-kall fra tester og seed.
- **Rule:**
  - **Kilde:** `ki.er_testmodus()` er eneste kilde. Den er sann når `TESTMODUS` er `1`, `true`, `yes` eller `on`, eller når API-nøkkelen mangler. `ki.tving_testmodus()` slår testmodus på for tester og seed.
  - **Mock-svar:** I testmodus slår `generer` opp `innhold.sha256` i `ki/mock/manifest.json` (`{sha256: dokument}` og `standard`). Den returnerer de første N spørsmålene fra `ki/mock/<dokument>/<vanskelighetsgrad>.json`, med `modell` og `prompt_versjon` fra filens metadata. En ukjent fil gir standarddokumentet med `forhandslagret=True`, også en PPTX eller et bilde.
  - **Lage mock-svarene:** `manage.py lag_mocksvar` kjører testdokumentene mot ekte modell med 30 spørsmål per nivå og skriver mock-filene og manifestet.
  - **Malene:** En context processor gir malene flagget til testmodus-stripen.
  - **Forsinkelse (endret 29.11):** I testmodus venter `generer` i `TESTMODUS_FORSINKELSE` sekunder (standard 10) før mock-svaret returneres, så S8 oppfører seg som med ekte modell. Bare steget `lager` venter. `ki.tving_testmodus()` setter forsinkelsen til 0, så tester, CI og seed ikke venter. Ingen kode utenfor `ki` leser innstillingen.
  - **Sammendrag (endret 6.12, FR-36):** I testmodus kaller `oppsummer` aldri API-et. Sammendraget lages lokalt og likt hver gang fra teksten i notatet: de første setningene, to og to, og begreper som står med stor forbokstav eller går igjen, med den første setningen de står i som forklaring. En PDF som ellers sendes hel, får teksten hentet ut med pypdf. Har teksten ingen vanlige setninger, brukes linjene, og lange biter kuttes. En PDF uten tekst som kan hentes ut lokalt, og et bilde (endret 6.12), gir et kort merket sammendrag, ikke en feil. En PPTX gir sammendraget fra teksten. Utkastet har `testmodus=True` og `modell="testmodus"`, og malen merker det «Testmodus» i stedet for «Laget av KI». Forsinkelsen er `TESTMODUS_FORSINKELSE`, men høyst 3 s, og 0 etter `tving_testmodus()`.

### AD-13 – Svar lagres med vanlige skjemaer, HTMX bare som forbedring

- **Binds:** FR-17, FR-18, NFR-8
- **Prevents:** At deler av quizflyten krever JS mens andre ikke gjør det.
- **Rule:** Neste, Forrige og Lever er POST-skjemaer mot `/okter/<id>/sporsmal/<nr>/` og `/okter/<id>/lever/`, og de virker uten JavaScript. HTMX kan legges på, men skal treffe de samme endepunktene, og en mislykket lagring viser feilmeldingen ved knappen. Bare genereringskjeden (AD-9) krever JavaScript. Opplastingsfremdriften (S6b) og fokusfellen i personvern-dialogen (S1b) er forbedringer. Uten JavaScript sendes skjemaene på vanlig måte.

### AD-14 – Sletting skjer bare via emnet, notatet, quizen eller kontoen

- **Binds:** FR-6, FR-8, FR-10, FR-32, FR-33, FR-34, FR-38, NFR-3
- **Prevents:** Filer som blir liggende igjen på disken, filer som forsvinner mens notatet står igjen, og sletting av andre enkeltdeler, som et enkelt spørsmål eller forsøk.
- **Rule:**
  - **Rekkefølge:** `slett_emne(emne)` samler filstiene og sletter emnet med cascade i `transaction.atomic`. Filene slettes i `transaction.on_commit`, og filer som mangler, ignoreres.
  - **Slette notat (endret 3.12):** `services.sletting.slett_notat(notat)` gjør det samme for ett notat i én `transaction.atomic`. Først fjernes notatets spørsmål fra øvingene for hele emnet (unntaket i AD-16), så slettes notatet med cascade (quizer, jobber, forsøk, notatøvinger, svar og feilbankrader), og fila slettes i `on_commit`. Loggmeldingen om slettingen skrives også i `on_commit`.
  - **Slette quiz (endret 6.12, FR-34):** `services.sletting.slett_quiz(quiz)` gjør det i én `transaction.atomic`. Først fjernes quizens spørsmål fra øvingene for notatet og for hele emnet (unntaket i AD-16), så slettes quizen med cascade (spørsmål, alternativer, forsøk, svar og feilbankrader). Jobben som laget quizen, blir stående, men `raatt_svar` tømmes, fordi den har teksten til quizen. En ferdig jobb uten quiz gir `HX-Redirect` til notatet fra `/jobber/<id>/steg/`. Notatet og fila røres ikke.
  - **Slette konto (endret 6.12, FR-38):** `services.sletting.slett_bruker(bruker)` låser først brukerraden (`select_for_update`) og sletter så hvert av brukerens emner med `slett_emne` og til slutt brukeren, i én `transaction.atomic`. Filene til notater som er kommet til mens emnene ble slettet, samles før brukeren slettes. Alle filene slettes i `on_commit`, som for `slett_emne`. Feiler noe, rulles alt tilbake, og ingen fil slettes. Bare rader med brukeren som eier røres. Viewet logger brukeren ut etterpå.
  - **Filslettingen:** `services.sletting.slett_filer(filnavn)` brukes av `slett_notat`, `slett_emne` og `last_opp`, uten kopi.
  - **Modulen:** `services/sletting.py` har `slett_notat`, `slett_quiz`, `slett_bruker` og `slett_filer`. Bare den og `services/emner.py` kan kalle `.delete()` på disse modellene og på `Bruker`, og en test sjekker det.
  - **Bare her:** Ingen andre steder enn `slett_emne`, `slett_notat`, `slett_quiz` og `slett_bruker` sletter `Notat`, `Quiz`, `Okt`, `Feilbankrad` eller `Bruker`.
  - **Filfeltene på `Notat`:** `fil` (`FileField`, `notater/<eier-id>/<uuid4><endelse>`), `originalnavn`, `filtype` ∈ {`pdf`, `docx`, `txt`, `pptx`, `jpg`, `png`} (de tre siste fra 6.12, `.jpeg` lagres som `jpg`) og `storrelse` (maks 50 MB, endret 6.12).
  - **ZIP (endret 6.12, FR-33):** `last_opp_zip` pakker ut sikkert: bare filnavnet brukes, mapper, skjulte filer og `__MACOSX/` hoppes over, hver fil leses med en grense på 50 MB, ZIP i ZIP hoppes over, og ZIP-en avvises over 1000 oppføringer, 50 filer eller 500 MB utpakket. Feiler noe, rulles radene tilbake og filene som er skrevet, slettes med `slett_filer`. `Sammendrag` slettes med notatet (cascade) og har ingen filer (endret 6.12, FR-36). `Zipopplasting` (`emne`, `opprettet`, `vanskelighetsgrad`, `antall`, `overhoppet` som JSON) slettes med emnet (cascade). Jobbene får `zipopplasting` satt til null hvis den forsvinner.
  - **Navnet på `Notat` (endret 29.11):** `navn` settes av `last_opp` til `originalnavn` uten endelse, og kan endres med `services.notater.gi_nytt_navn(notat, navn)`, med samme rensing og lengde som for emner. Navnet trenger ikke være unikt. `originalnavn` endres aldri. Malene og sidetitlene viser alltid `navn`.

### AD-15 – Egen brukermodell fra første migrering

- **Binds:** FR-1, FR-2, FR-7, FR-37, FR-38
- **Prevents:** At én utvikler bruker Djangos `User` med en profilmodell mens en annen lager en egen brukermodell.
- **Rule:**
  - **Modellen:** `kontoer.Bruker` arver `AbstractUser`, med `username = None`, `email` som unik `USERNAME_FIELD`, `REQUIRED_FIELDS = []` og `vilkar_godtatt` (tidspunkt, kan være tomt).
  - **Manager:** `BrukerManager` har `create_user(email, password)`. E-post lagres alltid med små bokstaver.
  - **Oppsett:** `AUTH_USER_MODEL = "kontoer.Bruker"` settes før første `migrate`.
  - **Passord og sletting (endret 6.12, FR-37, FR-38):** Passordet endres med Djangos `PasswordChangeForm` og de samme passordreglene som ved registrering. Etterpå kalles `update_session_auth_hash`, så brukeren blir innlogget, mens andre økter logges ut. Kontoen slettes med `slett_bruker` (AD-14) etter at passordet er bekreftet. Testbrukeren (`kontoer.testbruker.EPOST`) kan verken endre passord eller slettes, og viewene avviser det. Så kalles `logout`, og statusmeldingen legges til etter utloggingen, så den vises på S1.

### AD-16 – Innholdet i en økt låses når den opprettes

- **Binds:** FR-10, FR-17, FR-18, FR-22, FR-23, FR-31, FR-34
- **Prevents:** At en øvingsøkt endrer seg når feilbanken endres i en annen fane, og at alternativene stokkes på nytt når brukeren kommer tilbake.
- **Rule:**
  - **Format:** `Okt.innhold` er en `JSONField` med formatet `[{"sporsmal": <id>, "alternativer": [<id>, <id>, <id>]}, …]` i visningsrekkefølge, og listen endres aldri, med ett unntak under.
  - **Unntak ved sletting av notat (endret 3.12):** En øving for hele emnet kan ha spørsmål fra notatet som slettes. `slett_notat` fjerner dem fra `innhold`. En levert økt får `poengsum` og `antall` regnet på nytt fra svarene som er igjen, og en økt som blir tom, slettes. Øktene slettes ikke ellers, fordi riktige svar på spørsmål fra andre notater teller i dekningsgraden deres (AD-4, FR-6).
  - **Unntak ved sletting av quiz (endret 6.12):** Det samme gjelder når en quiz slettes. `slett_quiz` fjerner quizens spørsmål fra øvingene for notatet og for hele emnet, med samme funksjon som `slett_notat`. Forsøkene på quizen slettes med quizen (FR-34).
  - **Forsøk:** inneholder quizens spørsmål i quizens rekkefølge, uten meldte spørsmål (FR-31). En quiz der alle spørsmålene er meldt, kan ikke startes.
  - **Øvingsøkt:** inneholder `apne_rader(omfang)` når økten opprettes, der omfanget er notatet eller emnet (AD-6). Det vil si spørsmålene med åpen `Feilbankrad`, uten meldte spørsmål, sortert på når raden ble opprettet.
  - **Telleren (endret 29.11):** Tallet N på «Øv på feil (N)» er `apne_rader(omfang).count()`, altså den samme kilden som innholdet i en ny økt. Knappen på resultatsiden har samme omfang som økten som ble levert.
  - **Meldt etter start:** et spørsmål som meldes mens det står i en påbegynt økt, blir stående og må besvares. Ved levering gir det `ingen` (AD-2), og poengsummen telles som før.
  - **Stokking:** Alternativene stokkes for begge typer.
  - **Bruk:** Visning, telling av hva som mangler, levering og resultat bruker bare listen.
  - **Fortsett-lenken (endret 29.11):** `forste_ubesvarte(okt)` gir nummeret på det første spørsmålet uten svar, eller `None` når alle er besvart. Lenken peker på det spørsmålet, eller på S10 ved `None`. Teksten på kortene bruker den samme funksjonen: «spørsmål N av M», eller «alle M besvart».
  - **Knappen «Øv på feil»:** Knappen gjelder ett omfang. En påbegynt øvingsøkt med samme omfang kan fortsettes selv om feilbanken er blitt tom. Knappen er bare låst når `apne_rader(omfang)` er tom og det ikke finnes noen påbegynt øvingsøkt med samme omfang. En påbegynt øving på et notat påvirker ikke knappen for emnet, og omvendt.

### AD-17 – `lagre_svar` er eneste måte å skrive et svar på

- **Binds:** FR-17, FR-18, FR-19
- **Prevents:** Doble svar som teller dobbelt, endringer i leverte økter, og alternativer fra feil spørsmål.
- **Rule:** `services.okter.lagre_svar(okt, sporsmal, alternativ)` avviser svaret hvis økten ikke er påbegynt, hvis spørsmålet ikke står i `okt.innhold`, eller hvis alternativet ikke hører til spørsmålet. Ellers kjører den `update_or_create` på (`okt`, `sporsmal`) og oppdaterer `sist_endret`. En levert økt endres aldri, og forsøk på det sender brukeren til resultatsiden.

### AD-18 – Levering er en betinget statusovergang

- **Binds:** FR-17, FR-19, FR-21, FR-23
- **Prevents:** Dobbel levering ved dobbeltklikk eller to faner.
- **Rule:** `lever_okt(okt)` kjører i én `transaction.atomic`. Første skriving er `Okt.objects.filter(pk, status="pabegynt").update(status="levert", levert_tidspunkt=now())`. Endres 0 rader, gjør funksjonen ingenting mer. Deretter, i samme transaksjon: sjekk av at alle spørsmål er besvart (ruller tilbake hvis ikke), `registrer_svar` for hvert spørsmål i `okt.innhold`, og lagring av `poengsum`, `antall` og `Svar.hendelse`.

### AD-19 – Ingen eksterne kall inne i en databasetransaksjon

- **Binds:** FR-12–FR-15, FR-18
- **Prevents:** At SQLite holder skrivelåsen i opptil 120 s, slik at resten av appen får «database is locked».
- **Rule:** `ATOMIC_REQUESTS` er av. Ingen funksjon kaller `ki` mens en transaksjon er åpen. Statusoverganger i genereringen committes før og etter KI-kallet, hver for seg. SQLite kjører med `OPTIONS = {"transaction_mode": "IMMEDIATE", "timeout": 20}`.

### AD-20 – Fasiten er skjult til spørsmålet er lært, eller studenten selv ber om den

- **Binds:** FR-19, FR-22, FR-23, FR-31, FR-35
- **Prevents:** At fasiten lekker via malen, for eksempel som en klasse, et dataattributt eller rekkefølgen, og at studenten ser fasiten uten å ha bedt om den.
- **Rule:** `er_riktig` og `begrunnelse` sendes aldri til malene for Quiz og Øv på feil (S9, S10 og spørsmålene på S12). Resultatsidene viser fasit og begrunnelse i resultatlista bare for svar med `hendelse=laert`, eller når `fasit_synlig(sporsmal)` er sann (`laert_tidspunkt` er satt), og aldri for et meldt spørsmål. Fasiten for de andre feil svarene i økten, også meldte (og et som er både lært og meldt, fordi raden da ikke har fasit), står bare i `skjult_fasit` fra viewet `resultat`, og malen legger den i en lukket `<details class="fasitboks" data-boks="feil">` «Se fasit for feil svar» (FR-35). Spørsmålene som ble besvart riktig, står i `riktige_svar` med svar og begrunnelse, og malen legger dem i en lukket `<details class="fasitboks" data-boks="riktige">` «Vis riktige svar». Ingen av boksene er `open` fra start, og å åpne dem er ren visning: ingen forespørsel og ingen endring av feilbank, poengsum eller dekningsgrad. Rettingen skjer i tjenestelaget. *(Endret 6.12.2026, spec-vis-riktige-svar. Endret 8.12.2026 etter brukertest 6.5, F2: «Vis riktige svar» viste fasiten for feil svar, men navnet ble lest som svarene som var riktige. Den viser nå de riktige svarene, og fasiten har fått sin egen boks.)*

### AD-21 – Seed lager testdata gjennom de vanlige tjenestene

- **Binds:** FR-27, FR-28, FR-30
- **Prevents:** Testdata med en annen form enn ekte data, og seed som kaller det ekte API-et.
- **Rule:** `manage.py seed_testdata` kjører i `ki.tving_testmodus()` og bruker bare tjenester: `last_opp` med filer fra `testdokumenter/`, `generering.generer_synkront`, som kjører de samme stegfunksjonene etter hverandre, og `lagre_svar` og `lever_okt` med faste svar. Resultatet er quizer, leverte forsøk, en feilbank og ett påbegynt forsøk. Kommandoen kan kjøres flere ganger: finnes testbrukeren, slettes emnene hens med `slett_emne` før de lages på nytt.

### AD-22 – En ny klone kjører uten `.env`

- **Binds:** FR-27, FR-29, FR-30, NFR-4
- **Prevents:** At sensor møter en app som ikke starter, eller ulike oppstartssteg i README og kode.
- **Rule:**
  - **Standardverdier:** Uten `.env` gjelder `DEBUG=True`, en fast utviklingsnøkkel for `SECRET_KEY` merket usikker, `ALLOWED_HOSTS=localhost,127.0.0.1` og testmodus på.
  - **Oppstart:** README og koden bruker nøyaktig disse stegene: `uv sync` (eller `pip install -r requirements.txt`), `python manage.py migrate`, `python manage.py seed_testdata`, `python manage.py runserver`.
  - **Mobiltest:** `ALLOWED_HOSTS` kan utvides i `.env` for testing fra mobil på samme nett. Dette er ikke hosting.

### AD-23 – Vilkår godtas ved første innlogging

- **Binds:** FR-7, FR-38, NFR-3, NFR-9
- **Prevents:** At vilkårene sjekkes forskjellig på ulike sider, og at en fil lastes opp før vilkårene er godtatt.
- **Rule:**
  - **Mellomvare:** `VilkarMiddleware` ligger etter `LoginRequiredMiddleware`. En innlogget bruker med tom `vilkar_godtatt` sendes til `/vilkar/` (S1b) med `next`. Unntatt er `/vilkar/`, `/personvern/`, utlogging, statiske filer og `/konto/` og `/konto/slett/` (GET og POST), så kontoen alltid kan slettes (FR-38, GDPR art. 17, endret 6.12). `/konto/passord/` er ikke unntatt.
  - **Godta:** POST på `/vilkar/` kaller `studier.services.vilkar.godta_vilkar(bruker)`, som setter tidspunktet, og sender brukeren til `next`. Dette er eneste sted som skriver `vilkar_godtatt` (AD-1).
  - **Kontroll:** `services.notater.last_opp` avviser opplasting når `vilkar_godtatt` er tom, også når mellomvaren er omgått.
  - **Uten JavaScript:** `/vilkar/` er en vanlig side. JavaScript gjør den til en modal med `aria-modal` og fokusfelle.

## Konsistenskonvensjoner

| Område | Konvensjon |
| --- | --- |
| Navn i kode | Norske identifikatorer uten æ, ø og å (`Sporsmal`, `Okt`, `Feilbankrad`, `vilkar_godtatt`). Ord fra PRD-ens ordliste brukes med samme betydning. |
| Navn i grensesnitt | Norsk med æ, ø og å, ordene fra ordlisten, tone etter EXPERIENCE.md. |
| Faste verdier | `vanskelighetsgrad` ∈ {`lett`, `middels`, `vanskelig`}. Andre faste verdier er definert i AD-ene. Alle lagres som `TextChoices`. |
| URL-er | `/` (S3 Oversikt), `/emner/ny/` (S16), `/emner/<id>/`, `/emner/<id>/navn/`, `/emner/<id>/ov/` (øving på emnet), `/emner/<id>/last-opp/` (S5/S6), `/emner/<id>/slett/` (S13), `/notater/<id>/`, `/notater/<id>/navn/`, `/notater/<id>/slett/` (S13b, GET bekreftelse, POST sletter, FR-10), `/notater/<id>/ov/` (øving på notatet), `/notater/<id>/sammendrag/` (POST «Lag sammendrag» og «Prøv igjen», med valgfri `zip` for å gå tilbake til S8b, FR-36), `/notater/<id>/sammendrag/steg/` (POST, HTMX), `/quizer/<id>/start/`, `/quizer/<id>/slett/` (S13c, GET bekreftelse, POST sletter, FR-34), `/jobber/<id>/` (S8), `/jobber/<id>/steg/`, `/zip/<id>/` (S8b, GET fremdrift, POST «Prøv igjen» med `notat`, FR-33), `/zip/<id>/steg/`, `/okter/<id>/sporsmal/<nr>/`, `/okter/<id>/lever/` (GET viser S10, POST leverer), `/okter/<id>/resultat/`, `/okter/<id>/meld/<nr>/` (GET bekreftelse, POST melder spørsmålet, FR-31), `/vilkar/` (S1b), `/personvern/` (S15), `/konto/` (S17, FR-37 og FR-38), `/konto/passord/` (bare POST, FR-37), `/konto/slett/` (S18, GET bekreftelse, POST sletter, FR-38). S-numrene viser til EXPERIENCE.md. Heltalls-pk. |
| Tid og språk | Lagres i UTC (`USE_TZ=True`) og vises i `Europe/Oslo`. Sidens `lang="nb"`. Spørsmål og alternativer får `lang="{{ quiz.sprak }}"` når språket ikke er norsk. |
| Brukerendringer | Skjema → tjeneste → redirect (POST/redirect/GET). HTMX-svar er fragmenter i `templates/<app>/_<navn>.html`. CSRF-token sendes i `hx-headers` på `<body>`. |
| Feilmeldinger | Tekster i `farequiz/feilmeldinger.py`. Plassering og roller etter EXPERIENCE.md. |
| Konfigurasjon | `settings.py` leser `.env`: `ANTHROPIC_API_KEY`, `KI_MODELL` (standard `claude-sonnet-5-5`), `TESTMODUS`, `TESTMODUS_FORSINKELSE` (sekunder, standard 10), `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`. `.env.example` holdes oppdatert. |
| Logging | Djangos standard logging til konsollen. Feilede jobber logges med jobb-ID og feilkode, aldri med filinnhold. |
| Migreringer | Alle modeller i AD-6, AD-7, AD-9, AD-14 og AD-15 lages i første story. Migreringer committes. Ved konflikt lages din egen migrering som ikke er merget, på nytt etter rebase. `Okt.emne` og `Notat.navn` (29.11) lages hver med en datamigrering som fyller feltet for eksisterende rader, fra `notat.emne` og fra `originalnavn` uten endelse. |
| Tester | `manage.py test` med testmodus tvunget på. Regneeksemplene i FR-24 og FR-25 er testtilfeller. En test sjekker at quizsiden ikke skiller ut det riktige alternativet (AD-20), og testene for resultatsiden sjekker at fasiten for feil svar bare står i den lukkede «Se fasit for feil svar», og at de riktige svarene står i den lukkede «Vis riktige svar» (`del_fasitboks` og `del_riktigboks` i `studier/tests/fabrikk.py`). |
| CSS og JS | Tailwind v4: `static/src/app.css` (`@theme` med tokens fra Martins DESIGN.md) bygges med `tailwindcss -i static/src/app.css -o static/css/app.css --minify`, og resultatet committes. htmx ligger som `static/js/htmx.min.js`, aldri via CDN. `favicon.svg` og `kart.svg` fra prototypen ligger i `static/img/`. |
| Avhengigheter | `uv add`, og `uv export --no-hashes -o requirements.txt` ved hver endring. |
| CI og kodestil | `.github/workflows/test.yml` kjører `ruff check`, `ruff format --check` og `manage.py test` (testmodus, uten nøkkel) på hver pull request mot `main`. Rød CI merges ikke. Lages i første story. |

## Stack

| Navn | Versjon |
| --- | --- |
| Python | 3.14 |
| Django | ≥ 5.2.19, < 6.0 |
| anthropic (Python-SDK) | ≥ 2.8, < 3 |
| Claude-modell | `claude-sonnet-5-5` |
| python-docx | 1.2.0 |
| pypdf | ≥ 7.2, < 8 |
| python-pptx | ≥ 1, < 2 |
| Pillow | ≥ 12, < 13 |
| python-dotenv | 1.2.4 |
| htmx | 2.0.11 |
| Tailwind CSS (frittstående CLI) | 4.3.x |
| SQLite | følger med Python |
| uv | ≥ 0.13 |

## Strukturfrø

```text
G82-bull-knold-skjerven/
  manage.py
  pyproject.toml, uv.lock, requirements.txt
  .env.example, .gitattributes      # testdokumenter/** binary, ki/mock/** -text
  farequiz/            # settings, urls, feilmeldinger.py
  kontoer/             # Bruker, BrukerManager, innlogging, registrering, kontosiden
  studier/
    models.py          # Emne, Notat, Quiz, Sporsmal, Alternativ, Okt, Svar, Feilbankrad, Genereringsjobb, Zipopplasting, Sammendrag
    services/          # notater, zip, generering, sammendrag, okter, feilbank, dekningsgrad, emner, sletting, vilkar
    tilgang.py
    management/commands/seed_testdata.py
  ki/
    __init__.py        # les_fil, generer, sjekk, oppsummer, er_testmodus, tving_testmodus, visningsnavn, PROMPT_VERSJON
    management/commands/lag_mocksvar.py
    mock/manifest.json, mock/<dokument>/<vanskelighetsgrad>.json
  testdokumenter/
  templates/
  static/src/app.css, static/css/app.css, static/js/htmx.min.js
  media/               # i .gitignore
  db.sqlite3           # i .gitignore
```

```mermaid
erDiagram
  Bruker ||--o{ Emne : eier
  Emne ||--o{ Notat : har
  Notat ||--o{ Quiz : har
  Notat ||--o{ Genereringsjobb : har
  Emne ||--o{ Zipopplasting : har
  Zipopplasting |o--o{ Genereringsjobb : "driver"
  Notat ||--o| Sammendrag : har

  Genereringsjobb ||--o| Quiz : gir
  Quiz ||--|{ Sporsmal : har
  Sporsmal ||--|{ Alternativ : "har 3"
  Emne ||--o{ Okt : "eier-sti"
  Notat |o--o{ Okt : "forsok, notatøving"
  Quiz ||--o{ Okt : "forsok"
  Okt ||--o{ Svar : har
  Svar }o--|| Sporsmal : gjelder
  Svar }o--|| Alternativ : valgt
  Sporsmal ||--o| Feilbankrad : "høyst én"
```

```mermaid
flowchart LR
  subgraph Maskin[Lokal maskin]
    B[Nettleser] --> R[Django runserver]
    R --> DB[(db.sqlite3)]
    R --> FS[(media/)]
  end
  MOB[Mobil på samme nett, bare test] -.-> R
  R -->|bare når testmodus er av| API[Anthropic API]
```

## Kapabilitet → arkitektur

| Område | Ligger i | Styres av |
| --- | --- | --- |
| Konto og innlogging (FR-1, FR-2, FR-37, FR-38) | `kontoer`, `services/sletting` | AD-1, AD-8, AD-14, AD-15 |
| Bare egne data (FR-3) | `studier/tilgang.py` | AD-8 |
| Emner (FR-4–FR-6) | `studier`, `services/emner` | AD-1, AD-14 |
| Vilkår og opplasting (FR-7, FR-8, FR-33) | `services/vilkar`, `services/notater`, `services/zip` | AD-1, AD-14, AD-15, AD-23 |
| Slette notat (FR-10) og quiz (FR-34) | `services/sletting` | AD-1, AD-3, AD-14, AD-16 |
| Lese fil og generere (FR-9, FR-11–FR-16) | `services/generering`, `ki` | AD-9, AD-10, AD-11, AD-19 |
| Sammendrag og begrepsliste (FR-36) | `services/sammendrag`, `ki/oppsummering` | AD-1, AD-9–AD-12, AD-14, AD-19 |
| Ta quiz (FR-17–FR-20, FR-35) | `services/okter` | AD-6, AD-7, AD-13, AD-16–AD-18, AD-20 |
| Feilbank og Øv på feil (FR-21–FR-23) | `services/feilbank`, `services/okter` | AD-2, AD-3, AD-5, AD-16, AD-20 |
| Progresjon (FR-24–FR-26) | `services/dekningsgrad` | AD-4, AD-5, AD-6 |
| Testmodus og testbruker (FR-27, FR-28) | `ki`, `seed_testdata`, `lag_mocksvar` | AD-12, AD-21 |
| Konfigurasjon og README (FR-29, FR-30) | `settings.py`, `.env.example`, README | AD-22 |
| KI-merking og sporbarhet (NFR-7, NFR-9) | `Quiz.modell`, `Quiz.prompt_versjon`, `Sammendrag.modell`, `Sammendrag.prompt_versjon`, maler | AD-11 |
| Språk (NFR-6, WCAG 3.1.2) | `Quiz.sprak`, `Sammendrag.sprak`, maler | AD-11, konvensjoner |

## Utsatt

- **Hosting:** v1 kjøres bare lokalt (NFR-4).
- **Bakgrunnsjobber og strømming:** Ikke i v1. AD-9 kan byttes ut uten å endre `ki`.
- **Prompttekst:** Eies av `ki`. Feltene i skjemaet er låst i AD-11.
- **PDF mot tekst, og Sonnet mot Haiku:** v1 sender PDF hel med Sonnet, unntatt PDF over 20 MB, som sendes som tekst (6.12). Viser testfasen noe annet, endres bare `ki.les_fil` eller `KI_MODELL`, og `PROMPT_VERSJON` økes.
- **Verdien av `effort` og faktisk genereringstid:** Måles i testfasen mot fristen på 120 s.
- **Generering uten JavaScript:** Ikke krevd. Tas opp hvis WCAG-testen viser behov.
- **Melde spørsmål som feil (faglærer 4.1):** PRD-endring, sendt til gruppa.
