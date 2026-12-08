---
name: FåreQuiz
description: Quizapp for studenter som lager quiz av forelesningsnotater. Tailwind CSS i Django-maler. Dokumentet beskriver bare det som avviker fra Tailwinds standarder.
status: final
created: 2026-11-11
updated: 2026-12-08
sources:
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/prd.md
  - ../../prds/prd-G82-bull-knold-skjerven-2026-11-11/addendum.md
colors:
  # Varm palett: sand, krem og espressobrun, med kaffebrun som hovedfarge og latte som detalj.
  # Kontrast er målt mot surface (#FAF7F2).
  surface: '#FAF7F2'               # kremhvit, kort og flashcard. 15.25:1 for ink
  surface-muted: '#F5EFE6'        # svak variasjon, bakgrunn i tallfelt og bak hover
  surface-sunken: '#E3D6C2'       # KI-merke og testmodus-banner. 6.10:1 for ink-secondary
  page-bg: '#EFE6D8'              # varm sand for hele siden, med prikkemønster
  border-subtle: '#DFD2BE'        # skillelinjer, prikkemønster og kortkanter, bare til pynt
  border-control: '#5C3A21'       # 9.44:1 mot surface. Kanter på inndatafelt og alternativer
  ink: '#2B1D14'                  # espressobrun, 15.25:1 mot surface
  ink-secondary: '#5E4636'        # 8.17:1 mot surface
  accent: '#D5BC96'               # latte, bare dekor, hover-bakgrunn og merke. Aldri tekst eller fremdrift
  accent-strong: '#5C3A21'        # kaffebrun, knapper, lenker, fokus, fremdrift og valgt alternativ. 9.44:1
  accent-hover: '#3E2716'         # 13.04:1 mot surface, hover og trykk på knapper
  card-hover: '#D5BC96'           # latte, bakgrunn på svaralternativ ved hover. 8.90:1 med ink
  success: '#3F624D'              # salvie, 6.41:1 mot surface. Riktig svar, med ✓
  error: '#963D1C'                # terrakotta, 6.59:1 mot surface, 5.70:1 mot page-bg og 7.04:1 med hvit tekst. Feil svar, med ✕. Endret 30.11 fra #A34420 (D6.3)
  surface-inverse: '#2B1D14'      # espressobrun, toppfelt og tallfliser. Ingen mørk modus i v1
  ink-inverse: '#FAF7F2'          # 15.25:1 mot surface-inverse
  ink-inverse-secondary: '#D5BC96' # 8.90:1 mot surface-inverse
  focus-inverse: '#D5BC96'        # latte, 8.90:1 mot surface-inverse, fokusring i toppfeltet
typography:
  # Systemfonter (Tailwinds font-sans). Ingen nettfonter, så appen virker uten nett.
  page-title:
    fontFamily: 'ui-sans-serif, system-ui, sans-serif'
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.3'
  section-title:
    fontFamily: 'ui-sans-serif, system-ui, sans-serif'
    fontSize: 18px
    fontWeight: '600'
    lineHeight: '1.4'
  question:
    fontFamily: 'ui-sans-serif, system-ui, sans-serif'
    fontSize: 20px
    fontWeight: '500'
    lineHeight: '1.45'
  body:
    fontFamily: 'ui-sans-serif, system-ui, sans-serif'
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.5'
  meta:
    fontFamily: 'ui-sans-serif, system-ui, sans-serif'
    fontSize: 14px
    fontWeight: '400'
    lineHeight: '1.4'
  score:
    fontFamily: 'ui-sans-serif, system-ui, sans-serif'
    fontSize: 36px
    fontWeight: '700'
    lineHeight: '1.1'
rounded:
  sm: 4px
  md: 6px
  lg: 8px
  full: 9999px
spacing:
  # Tailwinds 4-baserte skala brukes som den er. Bare navngitte unntak her.
  gutter-mobile: 16px
  gutter-desktop: 24px
  content-max: 768px              # max-w-3xl
  tap-min: 44px                   # minste høyde på knapper og alternativer
components:
  button-primary:
    background: '{colors.accent-strong}'
    foreground: '{colors.surface}'
    hover: '{colors.accent-hover}'
    radius: '{rounded.md}'
    minHeight: '{spacing.tap-min}'
  button-secondary:
    background: '{colors.surface}'
    foreground: '{colors.ink}'
    border: '1px solid {colors.border-control}'
    radius: '{rounded.md}'
    minHeight: '{spacing.tap-min}'
  button-danger:
    background: '{colors.error}'
    foreground: '{colors.surface}'
    radius: '{rounded.md}'
    minHeight: '{spacing.tap-min}'
  input:
    background: '{colors.surface}'
    border: '1px solid {colors.border-control}'
    radius: '{rounded.sm}'
    minHeight: '{spacing.tap-min}'
  option-card:
    background: '{colors.surface}'
    border: '1px solid {colors.border-control}'
    border-selected: '2px solid {colors.accent-strong}'
    background-selected: '{colors.surface-muted}'
    radius: '{rounded.lg}'
    minHeight: '{spacing.tap-min}'
  card:
    background: '{colors.surface}'
    border: '1px solid {colors.border-subtle}'
    radius: '{rounded.lg}'
  coverage-bar:
    track: '{colors.border-subtle}'
    fill: '{colors.accent-strong}'
    height: 8px
    radius: '{rounded.full}'
  ai-badge:
    background: '{colors.surface-sunken}'
    foreground: '{colors.ink-secondary}'
    radius: '{rounded.full}'
  test-mode-banner:
    background: '{colors.surface-sunken}'
    foreground: '{colors.ink}'
    border-bottom: '2px solid {colors.accent}'
  result-mark-correct:
    foreground: '{colors.success}'
  result-mark-wrong:
    foreground: '{colors.error}'
  focus-ring:
    outline: '2px solid {colors.accent-strong}'
    offset: 2px
---

## Merkevare og stil

FåreQuiz skal føles **effektiv, enkel og seriøs, med litt mer liv enn et skjema**. Den er et verktøy for studenter som skal lære noe. Flatene er kremhvite og varme beige, og det er mye luft rundt innholdet. Terrakotta viser hva som er neste handling, og ochre gir små lekne detaljer. Startsiden peker alltid mot det neste studenten kan gjøre. Det er ingen konfetti eller maskoter. Fremgangen vises med tydelige markører, for eksempel lært-prikkene under «Øv på feil».

Tema: oppdagelsesreise og kart. Temaet er kjønnsnøytralt, pedagogisk og eventyrlystent, og det passer med de beige og brune jordfargene. Det viser seg i kartlinjene, ruten og fåret i ballongen.

Appen bruker Tailwind CSS i Django-maler og arver Tailwinds standarder for farger, avstand og skygger. Dette dokumentet beskriver bare avvikene: aksentfargen, typografien, minstestørrelser og noen få egne komponenter. Den ferdige CSS-filen fra Tailwind committes i repoet, slik at sensor ikke trenger Node eller et byggesteg.

## Farger

Paletten er varm og holder seg til sand, krem og brunt. Kaffebrun er hovedfargen, latte er detaljen, og terrakotta og salvie brukes bare til tilbakemelding om svar. Paletten erstatter de kalde grå, svarte og grønne fargene og er valgt for å være varm og innbydende.

- **Tonet bakgrunn (`{colors.page-bg}`)** er bakgrunnen for siden, fra topp til bunn. Den har svake høydekoter i `{colors.border-subtle}` (`kart.svg`), en stiplet rute i `{colors.accent}` og en diskret kompassrose. Kartlinjene gir tekstur og dybde, men de skal ikke konkurrere med kortene.
- **Krem (`{colors.surface}`)** er bakgrunnen for kort og flashcard. Kortene har en brunlig skygge (`rgba(62, 39, 35, 0.12)`), slik at de løfter seg frem.
- **Tekst:** Vanlig tekst bruker `{colors.ink}` (espressobrun, 15,25:1). Hjelpetekst og metadata bruker `{colors.ink-secondary}`, med 8,17:1.
- **Kaffebrun (`{colors.accent-strong}`)** er hovedknapper (med krem tekst), lenker, fokusring, fremdriftslinje og valgt svaralternativ. Hover-tilstand på knapper er `{colors.accent-hover}`.
- **Latte (`{colors.accent}`)** er dekorativ. Den brukes til hover-bakgrunn på svaralternativ (`{colors.card-hover}`), til ikonet i logoen og til dekor. Latte gir for lav kontrast mot sand (1,48:1) til å være kant, ikon eller fremdrift alene, så den brukes ikke til noe som må synes.
- **Terrakotta (`{colors.error}`, `#963D1C`)** brukes bare til feil svar og som aksent i «Øv på feil». Den erstatter den skarpe rødfargen. Vi bruker ikke `#C85A32`, fordi den bare gir 4,23:1 med hvit tekst, under WCAG-kravet på 4,5:1. **Endret 30.11 (D6.3):** Fargen var `#A34420`, men feiltekst rett på sidebakgrunnen fikk 4,14:1 der en kartlinje gikk bak bokstavene (sluttkontrollen 6.3). `#963D1C` holder over 4,5:1 også der.
- **Salvie (`{colors.success}`, `#3F624D`)** brukes bare til riktig svar. Den erstatter den skarpe grønnfargen.

Tilbakemelding om svar skal alltid ha ikon og tekst i tillegg til farge: ✓ og «Riktig» for riktig svar, ✕ og «Feil» for feil svar.

Den eneste mørke flaten er toppfeltet og tallfliene (`{colors.surface-inverse}`). Resten av siden er lys. Det gir et moderne uttrykk uten mørk modus, som gruppa sa nei til for v1. Unngå gradienter, flere farger enn de som står her, og farget bakgrunn bak tekst.

## Typografi

Appen bruker systemfonter (Tailwinds `font-sans`). De er raske, ser kjente ut på alle enheter og krever ingen nedlasting.

- `{typography.page-title}`: én per side, for eksempel emnenavnet eller notatnavnet.
- `{typography.section-title}`: deloverskrifter som «Quizer», «Historikk» og «Lag ny quiz».
- `{typography.question}`: selve spørsmålsteksten i quiz og «Øv på feil». Den er større enn brødteksten, fordi den er det viktigste på skjermen.
- `{typography.body}`: alt annet, inkludert svaralternativene.
- `{typography.meta}`: dato, antall, vanskelighetsgrad og KI-merket.
- `{typography.score}`: poengsum og dekningsgrad i prosent. Tallene bruker `tabular-nums`, slik at de står på linje.

All tekst angis i `rem`, slik at 200 % tekstforstørrelse virker (WCAG 1.4.4). Teksten skrives aldri i store bokstaver, og brødteksten er aldri mindre enn 16px på mobil.

## Layout og avstand

Siden har én kolonne med maks bredde `{spacing.content-max}` (768px), sentrert. Sidemargen er `{spacing.gutter-mobile}` på mobil og `{spacing.gutter-desktop}` fra `md` og oppover. Avstand følger Tailwind-skalaen (4, 8, 12, 16, 24, 32 px). Mellom seksjoner er det 32px, og mellom elementer i en liste 12px.

Knapper og svaralternativer er minst `{spacing.tap-min}` (44px) høye. Det er godt over WCAG-kravet på 24px (2.5.8). På mobil er knappene i quizen like brede som skjermen.

## Høyde og dybde

Kort skal løftes fra bakgrunnen. De kremhvite kortene har en tydelig, men lett skygge (`card`), og flashcardet i quizen har en litt tyngre skygge (`flashcard`). Skyggen er mørk nok til å se, men den er ikke tung. Kort som kan klikkes, løftes 2px når musepekeren er over, med mykere skygge. Bevegelsen slås av hvis brukeren har valgt redusert bevegelse. Toppfeltet har ingen skygge, siden det er mørkt.

## Hjørner

Hjørnene er avrundet, men forsiktig. Inndatafelt har `{rounded.sm}`, knapper `{rounded.md}`, og kort og svaralternativer `{rounded.lg}`. `{rounded.full}` brukes bare på dekningsstolpen og KI-merket.

## Komponenter

- **Hovedknapp (`button-primary`):** `{colors.accent-strong}` med krem tekst (`{colors.surface}`). Det er høyst én per skjermbilde, for eksempel «Lag quiz», «Neste», «Lever» eller «Last opp».
- **Sekundærknapp (`button-secondary`):** Kremhvit med brun kant, for «Forrige», «Avbryt», «Last opp», «Tilbake til innlogging» (S15) og «Tilbake til notatet» ved feil på S8.
- **Fareknapp (`button-danger`):** Terrakotta med hvit tekst. Brukes bare på bekreftelsessidene for sletting av emne (S13) og «Meld som feil».
- **Svaralternativ (`option-card`):** Hele kortet er en radioknapp med etikett. Et valgt alternativ får tykkere `{colors.accent-strong}`-kant, beige bakgrunn og en fylt radioknapp. Valget vises altså med form og ikke bare med farge. Det er tre alternativer, og de står under hverandre på alle skjermer.
- **Fremdriftslinje som reiserute (`progress`):** Ruten er stiplet i `{colors.accent-strong}`. Fyllet er en heltrukket linje. Et flagg i enden markerer målet, og en miniversjon av fåret i ballongen flyr langs ruten. Fåret står på enden av fyllet og flyttes med fremdriften. Det er dekorativt (`aria-hidden`), og «Spørsmål 3 av 10» gir informasjonen i tekst.
- **Dekningsstolpe (`coverage-bar`):** Samme reiserute som fremdriftslinjen: stiplet spor i `{colors.accent-strong}`, fyll i kaffebrun, fåret i ballongen på enden av fyllet og et flagg ved 100 %. Den er mindre på kort og på emnesiden. Prosenten står alltid som tekst ved siden av.
- **KI-merke (`ai-badge`):** Et beige merke med et lite ikon og teksten «Laget av KI». På quizsidene står den fulle teksten (se EXPERIENCE.md).
- **Testmodus-banner (`test-mode-banner`):** Et beige felt med teksten «Testmodus: quizene bruker mock-svar, ingen KI kalles». Det ligger under toppfeltet på alle sider når testmodus er på, med en tynn `{colors.accent}`-linje under.
- **Resultatmerke (`result-mark-*`):** Ikonene ✓ eller ✗ (SVG) sammen med teksten «Riktig» eller «Feil», i `{colors.success}` eller `{colors.error}`.
- **Kort (`card`):** For emner, notater og quizer i lister. Hele kortet er én lenke. Hvit bakgrunn, `{colors.border-subtle}`-kant og skyggen `0 4px 12px` med lav opasitet.
- **Skjemakort:** Skjemaene står i et kort med `{colors.border-control}`-kant og skygge: S1, S2, S6, S16 og «Lag ny quiz» på S7. Feltene er like brede som kortet, og hovedknappen er like bred som skjermen på mobil (designløkka 1.12.2026).
- **Tomt kort:** Tomme tilstander står i et lyst kort uten skygge, med tilstanden i halvfet og en setning under om hva man gjør videre, for eksempel «Ingen notater ennå. Last opp det første.» (S3, S4, historikken på S7).
- **Statusmelding (lagt til 6.12.2026):** Et kremhvitt kort øverst i innholdet med `{colors.border-subtle}`-kant, 4px `{colors.success}`-kant til venstre, skygge og halvfet tekst, som «Lært» på S12. Brukes for bekreftelser etter en handling, for eksempel «Notatet «HTML-forelesning» er slettet.» på S4 og «Emnet «Webutvikling» er slettet.» på S3. Den har `role="status"`, får fokus og vises bare én gang. En feil eller advarsel får 4px `{colors.error}`-kant og `role="alert"`. Malen er `templates/partials/meldinger.html`.
- **Advarselskort:** Et kort med 4px `{colors.error}`-kant til venstre, for handlinger som ikke kan angres: S13 Slett emne og «Meld som feil». «Avbryt» er sekundærknapp, og handlingen er fareknapp.
- **Svarkort (S11, S12):** Poengsummen står i et kort øverst, og hvert svar i sitt eget kort. Feil svar har 4px `{colors.error}`-kant til venstre, og lærte spørsmål på S12 har 4px `{colors.success}`-kant. Ikon og tekst står som før, så fargen er aldri eneste informasjon.
- **Vis riktige svar (`fasitboks`, lagt til 6.12.2026):** En lukket `<details>` etter svarlista på S11 og S12. `<summary>` ser ut som en sekundærknapp: `{colors.border-control}`-kant på `{colors.surface}`, halvfet tekst og minst `{spacing.tap-min}` høy, med pilen ▸ foran, som dreies ned når boksen er åpen. Den innebygde markøren er skjult. Teksten har antallet, for eksempel «Vis riktige svar (3)». Inne står en kort setning i `{colors.ink-secondary}` og ett kort per riktig besvart spørsmål med «Ditt svar var riktig» og «Begrunnelse», som svarkortene, med grønn kant til venstre som lærte spørsmål. Under står «Se fasit for feil svar (N)», som ser lik ut, med ett kort per feil svar med «Ditt svar», «Riktig svar» og «Begrunnelse», uten rød kant, fordi det er fasit og ikke et svar. *(Endret 8.12.2026 etter brukertest 6.5, F2.)* Klassene står i `static/css/input.css`.
- **Lengre tekst (`.tekst`):** Klassen i `static/css/input.css` gir overskrifter, avsnitt, lister og lenker stil uten klasser på hvert element. Brukes på S1b og S15.
- **Vilkår ved første innlogging (S1b):** En vanlig side med et kort, de fire punktene som liste og hovedknappen «Jeg har forstått og godtar». **Endret 1.12.2026 (designløkka):** Den var tegnet som en modal med fokusfelle, men er en vanlig side, fordi en modal ville vært en endring i funksjon. Siden virker uten JavaScript.
- **Flashcard (`flashcard`):** Spørsmålet i quizen og «Øv på feil». Kortet står midt på siden, maks 560px bredt, med større skygge enn `card`. Svaralternativene står under kortet, i en egen liste.
- **Svaralternativ, hover (`option-card:hover`):** Bakgrunnen blir `{colors.card-hover}` (latte), kanten blir `{colors.accent-strong}`, og alternativet løftes 1px. Teksten beholder full kontrast.
- **Fokusring (`focus-ring`):** 2px `{colors.accent-strong}` med 2px avstand, på alle elementer som kan få fokus. I toppfeltet brukes `{colors.focus-inverse}`, fordi den mørke fargen ikke har nok kontrast der. Den fjernes aldri (`outline: none` er forbudt).
- **Logo (`brand`):** Fåret i varmluftsballongen (`favicon.svg` og symbolet `faar-ballong`). Fåret er kremhvitt med kaffebrunt ansikt, og ballongen er latte med kaffebrun kurv. Strekene er rene og enkle, så ikonet også fungerer som fane-ikon (favikon). I toppfeltet farges kurv og strek i krem, for å være synlig på mørk flate.
- **Toppfelt (`topbar`):** `{colors.surface-inverse}` med `{colors.ink-inverse}`-tekst. «‹ Tilbake», «Meny» og «Logg ut» er like knapper med latte-kant.
- **Meny:** Valgene står i et kremhvitt panel under «Meny». Siden man står på, har 4px `{colors.accent-strong}`-kant til venstre, `{colors.surface-muted}` som bakgrunn og `aria-current="page"` (designløkka 1.12.2026).
- **Navigasjonspanel (`navpanel`, lagt til 3.12.2026):** Fra `lg` står et kremhvitt kort (`{colors.surface}`, `{colors.border-subtle}`-kant, samme skygge som de andre kortene (`shadow-md`), `{rounded.lg}`) til venstre for innholdet, 240px bredt. Øverst står «Emner» i halvfet `{colors.ink-secondary}` som en etikett, ikke en overskrift. Teksten er `{typography.meta}`-størrelse. Hvert emne og notat er en rad med en pil (▸, dreid ned når raden er åpen, 24px bred, `{colors.ink-secondary}`, `aria-hidden`) og navnet som lenke i `{colors.ink}`. Når musepekeren er over pilen, får bare pilen `{colors.surface-muted}` som bakgrunn. Over navnet får lenken sin egen bakgrunn i samme farge og understrek. Radene er omtrent 32px høye. Det er et unntak fra `{spacing.tap-min}` som bare gjelder PC, der panelet vises, og radene er fortsatt over 24px (WCAG 2.5.8). Notatene og quizene er rykket inn med en tynn `{colors.border-subtle}`-linje til venstre. Quizene står i `{colors.ink-secondary}`. Det man står i, er markert som i menyen: 4px `{colors.accent-strong}`-kant til venstre, `{colors.surface-muted}` som bakgrunn og halvfet skrift. Øverst i kortet, over «Emner», står søkefeltet (`navsok`, lagt til 6.12.2026) når brukeren har emner: etiketten «Søk i emner og notater» i halvfet `{colors.ink-secondary}`, som «Emner», og under den et felt i full bredde med `{colors.border-control}`-kant, `{colors.surface}` som bakgrunn og `{rounded.md}`. Under feltet står antall treff eller «Ingen treff» i `{colors.ink-secondary}`. Linja tar ingen plass når den er tom. Klassene står i `static/css/input.css`.
- **Sammendragskort (lagt til 6.12.2026, FR-36):** Et vanlig kort på S7, som «Dekningsgrad» og «Øv på feil», med overskriften «Sammendrag og begreper». Under overskriften står KI-merket (`ai-badge`) med modellnavnet og «Kan inneholde feil.» i `{colors.ink-secondary}`, eller et likt merke med teksten «Testmodus». Avsnittene står som vanlig brødtekst. Under dem står «Begreper» i halvfet og begrepene i en liste med begrepet i halvfet og forklaringen under i `{colors.ink-secondary}`. Mens sammendraget lages, står «Lager sammendrag …» i halvfet. En feil står i halvfet `{colors.error}` med hovedknappen «Prøv igjen» under. Ingen nye klasser.
- **Tallflis (`stat-tile`):** `{colors.surface-inverse}` med tallet i `{typography.score}` og en kort tekst under. Brukes på emnesiden for dekning og antall i feilbanken.

## Gjør og ikke gjør

| Gjør | Ikke gjør |
|---|---|
| Bruk `{colors.accent-strong}` til tekst, knapper og fokus, og `{colors.accent}` bare til dekor eller hover | Bruk `{colors.accent}` (latte) til tekst, kanter, ikoner eller fremdrift som må synes |
| Vis prosent som tekst ved siden av hver stolpe | La farge eller stolpelengde være eneste informasjon |
| Vis riktig og feil med ikon, tekst og farge | Vis riktig og feil bare med grønt og rødt |
| Ha høyst én hovedknapp per skjermbilde | Ha flere fargede knapper som konkurrerer |
| Gi knapper og alternativer minst 44px høyde | Bruk små tekstlenker som eneste handling på mobil |
| Hold deg til sand, krem og brunt, med latte som detalj | Bruk gradienter, konfetti eller flere figurer. Fåret i ballongen er den eneste figuren. |

## Designløkka (1.12.2026)

Alle skjermbildene ble gjennomgått i fem grupper etter D1 i møtet 29.11, med poeng på hierarki, lesbarhet, knapper og felt, plass, riktig info og konsistens. Komponentene over som er merket med designløkka, kom derfra. Poeng før og etter, bilder og hver endring står i [designloggen](../../../implementation-artifacts/designlokke/designlogg.md). Alle sidene endte på minst 4 av 5, og UU-kravene (axe, 320 px, 200 % zoom og 44 px trykkflate) holder.

## UI-løkka (3.12.2026)

Etter navigasjonspanelet ble alle tilstandene gjennomgått på nytt, se [designlogg.md](../../../implementation-artifacts/designlokke/designlogg.md). Fargene og tokenene er de samme som før. Endringene:

- **Sideoppsett:** Fra `lg` står panelet (16rem) og innholdet (48rem) som én sentrert gruppe med 2rem mellomrom. Bunnteksten følger innholdet.
- **H1:** fet, 24 px på mobil og 30 px fra `md`. Seksjonsoverskriftene (h2) er fortsatt 18 px, halvfet.
- **Valgrader i skjemaer** («Lag ny quiz» på S7):
  - Hver verdi er en rad med `{colors.border-control}`-kant, minst `{spacing.tap-min}` høy og tre i bredden fra `sm`.
  - Den valgte raden har 2px kant, `{colors.surface-muted}` og fet tekst.
  - Radioknappen har `accent-color: {colors.accent-strong}`.
- **Knapper i to nivåer:**
  - Hovedhandlinger er fylte (`{colors.accent-strong}`).
  - Handlinger som tar deg bort fra siden, for eksempel «Tilbake til notatet» og «Avslutt» på S11/S12, har `{colors.border-control}`-kant på `{colors.surface}`.
- **Sletting:**
  - Inngangen på S4 og S7 er en boks med 2px `{colors.error}`-kant og rød tekst på `{colors.surface}`.
  - «Slett quiz» på quizkortene (S7) er den samme boksen, men liten: 14 px tekst og smal luft, fortsatt minst `{spacing.tap-min}` høy. Den står etter «Ta quiz», så hovedhandlingen kommer først (lagt til 6.12.2026). «Vis eldre quizer (N)» under de tre nyeste quizkortene ser ut som «Vis riktige svar» (`fasitboks`, sekundærknapp med pilen ▸), og inne står de eldre kortene som før (lagt til 8.12.2026 etter brukertest 6.5, F5).
  - Den fylte røde knappen brukes bare på bekreftelsessidene (S13, S13b, S13c) og «Meld som feil».
- **Resultatlista (S11/S12):** Riktige svar er kompakte (14 px tekst, mindre luft, svak skygge). Feilene har full størrelse og 4px `{colors.error}`-kant.
- **S9:** KI-merket, posisjonen og reiseruten er like brede som spørsmålet (560 px).

## Forside (S1)

Forsiden for besøkende har en hero: overskrift og kort intro til venstre med knappen «Registrer deg», og en stabel med tre flashcards til høyre. Under heroen står tre kremhvite informasjonskort (last opp, ta quizen, øv på feilene), og så innloggingsskjemaet. Flashcardene er dekorative (`aria-hidden`), og informasjonen står i teksten. *(Lagt til 8.12.2026 etter brukertest 6.5, F4:)* Øverst i innloggingskortet står en boks med 4px `{colors.accent-strong}`-kant til venstre på `{colors.surface-sunken}`, med halvfet tekst «Første gang her? Du må lage en bruker før du kan logge inn.» og «Registrer deg» som sekundærknapp i full bredde.
