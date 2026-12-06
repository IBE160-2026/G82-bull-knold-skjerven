---
title: 'Bekreftelse etter sletting av notat og emne'
type: 'feature'
created: '2026-12-06'
status: 'done'
baseline_commit: '73b7a842d09a22173058a84f866451f429c6517f'
route: 'oneshot'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/architecture/architecture-G82-bull-knold-skjerven-2026-11-15-christian/ARCHITECTURE-SPINE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Etter at et notat er slettet (S13b → S4) eller et emne er slettet (S13 → S3), får man ingen bekreftelse. Skjermleserbrukere får ikke vite at slettingen gikk (`deferred-work.md`, «Ingen bekreftelse etter sletting», BH9).

**Approach:** Siden man kommer til, viser en kort statusmelding: «Notatet «<navn>» er slettet.» på S4 og «Emnet «<navn>» er slettet.» på S3. Meldingen står i et element med `role="status"` og ser ut som resten av appen (tokens fra DESIGN.md, et kort som andre meldinger).

**Beslutninger (godkjent av Magnus):**
- Meldingen lages med Djangos messages (context processoren `messages` er alt på), eller en annen løsning som tåler POST/redirect/GET.
- Meldingen vises én gang. Den er borte når siden lastes inn på nytt.

</frozen-after-approval>

## Implementation Notes

- **Views:** `slett_notat` og `slett_emne` i `studier/views.py` kaller `messages.success(...)` etter tjenesten og før redirect. Navnet hentes fra objektet i minnet, som fortsatt har det etter slettingen. Ingen endring i tjenestelaget (AD-1, AD-14), og flyten er fortsatt skjema → tjeneste → redirect.
- **Malen:** Ny `templates/partials/meldinger.html`, tatt med øverst i `<main>` i `base.html`, så den virker på alle sider som får en melding. Meldingen er en `<p role="status" tabindex="-1">`, og den første har `autofocus`. `fokus.js` flytter da fokus dit, fordi en skjermleser ikke leser opp `role="status"` som står på siden fra start (samme mønster som S11 og S1). Navnet escapes som annet innhold. Etter review: feil og advarsler (nivå `error` og `warning`) får `role="alert"` og `border-l-error`, mens suksess og info beholder `role="status"` og grønn stripe.
- **Utseende:** Samme kort som «Lært» på S12: `bg-surface`, `border-border-subtle`, grønn stripe `border-l-4 border-l-success`, `rounded-lg`, `shadow-md` og `font-semibold`. Alle klassene fantes i `static/css/app.css`, så CSS-en er ikke bygget på nytt.
- **Tester:** Ny `studier/tests/test_bekreftelse_sletting.py`: meldingen vises etter POST på begge slettesidene, med `role="status"` og `autofocus`, er borte ved ny innlasting, kommer ikke av GET på slettesidene, og navnet escapes (også i emnenavnet). Malen testes for seg: bare den første av to meldinger får `autofocus`, og feil og advarsel gir `role="alert"`. To nye axe-tester i `farequiz/tests_axe.py` (`test_s4_etter_sletting_av_notat`, `test_s3_etter_sletting_av_emne`) sletter via knappen og sjekker axe og at meldingen har fokus, med riktig tekst.
- **Endrede tester:** `test_notatet_er_borte_fra_s4_s3_og_dekningsgraden` (`test_slett_notat.py`) og `test_post_sletter_alt_og_fila_og_sender_til_s3` (`test_slett_emne.py`) sjekket at navnet ikke står på målsiden. Nå sjekker de meldingen ved første visning og at navnet er borte ved neste.
- **Dokumenter:** EXPERIENCE.md (skjermlista for S3, S4, S13 og S13b, «Sletting» og UU-tabellen for S3/S4, S13 og S13b), DESIGN.md (komponenten «Statusmelding») og `deferred-work.md` (`resolved:`-linje).
- **Verifisering:** `manage.py test` 746 OK. `manage.py test --tag nettleser` 53 OK (1 hoppet over: designbildene, som krever `DESIGNBILDER`). `ruff check` og `ruff format --check` grønne.
- **Å merke seg:** Meldingen står i `base.html`, så en melding som ikke er vist (for eksempel om redirecten går til en HTMX-respons), vises på neste hele side. I dag lager bare de to slettesidene meldinger.

## Review Triage Log

Blind Hunter, 12 funn:
- **Feil stilreferanse** (kortet er «Lært»-kortet på S12, ikke S11): low, patch.
- **DESIGN.md mangler komponenten:** low, patch.
- **Partialen ignorerer meldingsnivå:** low, patch (error og warning gir `role="alert"`).
- **Svake tester for autofocus og escaping:** low, patch.
- **S3 og S4 i EXPERIENCE.md:** low, patch.
- **Nettlesertesten sjekker ikke teksten:** low, patch.
- **`resolved:`-linja leses som et storynummer:** low, patch.
- **Specen er `in-progress` og mangler i diffen:** false. Den lukkes ved commit, og specs utelates bevisst fra diffen.
- **Banneret kan ta fokus fra en annen `autofocus` på siden:** low, avvist. I dag lager bare de to slette-viewene meldinger, og de sender til S3 og S4, som ikke har noen annen `autofocus`.
- **Doble «» rundt navnet:** avvist. Det er mønsteret som allerede brukes, for eksempel «Slette emnet «X»?» på S13.
- **Meldingen står over h1:** avvist. Det er samme mønster som de andre statusmeldingene som tar fokus.
