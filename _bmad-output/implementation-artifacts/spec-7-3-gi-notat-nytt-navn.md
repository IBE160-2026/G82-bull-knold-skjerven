---
title: 'Story 7.3: Gi notat nytt navn'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 'aecaf94ba4e7dec2f21365c4a8a5a7b5d1c69270'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Et notat vises med filnavnet, inkludert endelsen («forelesning-3.pdf»), og navnet kan ikke endres (MAG-06). Gruppa avgjorde i D5 at notater skal få et lesbart navn som kan endres, med det samme mønsteret som for emner (FR-32, AD-1, AD-14).

**Approach:** `Notat` får feltet `navn`. `last_opp` setter det til filnavnet uten endelse, og en datamigrering fyller det for eksisterende notater. `services.notater.gi_nytt_navn` er eneste sted som endrer navnet, og den kalles fra POST til `/notater/<id>/navn/` via en liten «Gi nytt navn»-`<details>` nederst på S7. Alle sider viser `navn` i stedet for `originalnavn`.

## Boundaries & Constraints

**Always:** Samme rensing og lengde som for emner (trim, ikke tomt, høyst 100 tegn) og de samme feilmeldingene («Navnet kan ikke være tomt.» og «Navnet kan være høyst 100 tegn.»). Navnet trenger ikke være unikt. `originalnavn` endres aldri. Notatet hentes med `hent_egen` (andres notat gir 404). Skjemaet virker uten JavaScript, og en feil står ved feltet med fokus dit (`role="alert"`, `autofocus`, `aria-invalid`, `aria-describedby`).

**Never:** Ingen endring av filen på disk eller av `fil`. Ingen unikhetssjekk. Ingen sletting av notater (AD-14). `originalnavn` skal ikke vises noe sted i grensesnittet.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Opplasting | `HTML-forelesning.pdf` | `navn` = «HTML-forelesning», `originalnavn` uendret | N/A |
| Fil uten stamme | `.txt` | `navn` = «.txt» (hele originalnavnet) | N/A |
| Langt filnavn | 120 tegn + `.pdf` | `navn` = de første 100 tegnene av stammen | N/A |
| Nytt navn | POST «  Uke 3  » | lagres som «Uke 3», redirect til S7 | N/A |
| Tomt navn | POST «   » | S7 med feilen ved feltet, `<details>` åpen | navnet uendret |
| For langt | POST 101 tegn | S7 med «Navnet kan være høyst 100 tegn.» | navnet uendret |
| Samme navn som et annet notat | POST «Uke 3» to ganger | begge lagres | N/A |
| Andres notat | POST til annen brukers notat | 404 | ingenting endres |
| Migrering | eksisterende `originalnavn` «a.txt» | `navn` = «a» | N/A |

</frozen-after-approval>

## Code Map

- `studier/models.py` -- `Notat`: nytt `navn = CharField(max_length=100)`. `__str__` gir `navn`.
- `studier/migrations/0002_notat_navn.py` -- ny: `AddField` med `default=""`, `RunPython` som fyller `navn` (stammen av `originalnavn`, eller hele `originalnavn` når stammen er tom, kuttet til 100), og `AlterField` uten default. Reversering: `RunPython.noop`.
- `studier/services/notater.py` -- `last_opp` (linje ~100) setter `navn`. Ny `navn_fra_fil(originalnavn)` og `gi_nytt_navn(notat, navn)`, som kopierer mønsteret i `studier/services/emner.py` (`_rens_navn` og én `UPDATE`, `Http404` hvis notatet er borte).
- `studier/forms.py` -- ny `NotatNavnForm` med samme felt og feilmeldinger som `EmneForm`, uten unikhetssjekk. Etiketten er «Navn på notatet».
- `studier/views.py` -- `notat` (linje ~283) deles i `_vis_notat(request, objekt, form, navn_form)`. Ny `endre_notatnavn` (POST) som `endre_navn` for emner. `_emne_kontekst` (linje ~176) og sidetittelen på S7 bruker `notat.navn`.
- `studier/urls.py` -- `notater/<int:pk>/navn/` → `endre_notatnavn`, navn `endre_notatnavn`.
- `farequiz/views.py` -- `_fortsett_rader`: `"notat": okt.notat.navn`.
- `templates/studier/notat.html` -- h1 og tittel bruker `navn`. «Gi nytt navn»-`<details>` nederst, kopiert fra `emne.html`.
- `templates/studier/emne.html`, `jobb.html`, `lever.html`, `meld.html`, `resultat.html`, `sporsmal.html` -- `originalnavn` → `navn`.
- Testene -- tester som slår opp på tekst som «notat.txt» i titler, brødsmuler og kort, må bruke navnet uten endelse. `farequiz/tests_axe.py` slår opp på `originalnavn` og kan stå.

## Tasks & Acceptance

**Execution:**
- [x] `studier/models.py`, `studier/migrations/0002_notat_navn.py` -- felt og datamigrering -- FR-32, AD-14.
- [x] `studier/services/notater.py` -- `navn_fra_fil`, `last_opp` og `gi_nytt_navn` -- AD-1.
- [x] `studier/forms.py`, `studier/views.py`, `studier/urls.py` -- skjema, view og URL -- FR-32.
- [x] Malene og `farequiz/views.py` -- vis `navn` overalt -- AD-14.
- [x] `studier/tests/test_notatnavn.py` -- ny: én test per rad i I/O-matrisen, pluss migreringsfunksjonen.
- [x] De eksisterende testene -- oppdater forventet tekst fra filnavn til navn.

**Acceptance Criteria:**
- Given et notat, when S3, S4, S7, S8, S9, S10, S11/S12 og meldesiden vises, then står `navn` i titler, brødsmuler, «Tilbake til …», kort og «Fortsett der du slapp», og `originalnavn` står ingen steder.
- Given S7, when siden vises, then står «Gi nytt navn» som en liten lenke nederst med `<details>`, og skjemaet er fylt med dagens navn.
- Given `seed_testdata`, when den kjøres, then har testbrukerens notater navn uten endelse.

## Design Notes

Ordet «Gi nytt navn» brukes for både emner og notater (D5). `navn_fra_fil` er en egen funksjon, så migreringen og `last_opp` gir samme resultat. Migreringen kan ikke importere fra `services` (historiske modeller), så den har en kopi av den samme linjen og en test som sammenligner dem.

## Verification

**Commands:**
- `uv run python manage.py makemigrations --check --dry-run` -- expected: «No changes detected» etter at 0002 er laget.
- `uv run python manage.py test` -- expected: alle tester OK.
- `uv run python manage.py migrate` og `uv run python manage.py seed_testdata` -- expected: kjører uten feil på den lokale databasen.

## Implementation Notes

- Implementert direkte i økta, ikke med en underagent: brukeren har ikke bedt om underagenter.
- `studier/models.py`: `Notat.navn` (100 tegn), `__str__` gir `navn`. Migrering `0002_notat_navn` med `AddField` (`preserve_default=False`) og `RunPython(fyll_navn, noop)`. Den egne `AlterField` fra specen trengtes ikke, fordi `preserve_default=False` gir et felt uten default.
- `navn_fra_fil`: stammen av filnavnet, trimmet, ellers hele filnavnet, ellers «Notat», kuttet til 100. `PurePosixPath(".txt").stem` er «.txt», så en fil uten stamme får hele navnet uten en egen gren. Migreringen har en kopi, og `test_migreringen_bruker_samme_regel` sammenligner dem.
- `studier/views.py`: `notat` kaller nå `_vis_notat(request, objekt, form, navn_form=None)`. `endre_notatnavn` (`@require_POST`) viser S7 med feilen og en ny `NyQuizForm` når navnet er ugyldig. `_emne_kontekst` bruker `notat.navn` i «Tilbake til …» og brødsmuler.
- Malene: `originalnavn` → `navn` i `emne`, `jobb`, `lever`, `meld`, `notat`, `resultat` og `sporsmal`. «Gi nytt navn»-`<details>` står nederst på S7, etter historikken.
- Testene: ny `studier/tests/test_notatnavn.py` (13 tester, én per rad i matrisen og migreringsfunksjonen). Forventet tekst er oppdatert fra «notat.txt» til «notat» i titler, brødsmuler og kort. Helperen `_notatkort` i testene for S4 tar fortsatt filnavnet og leter etter navnet uten endelse. `test_tilgang_urler` har fått oppsett for `studier:endre_notatnavn`, og `fabrikk.lag_kjede` gir notatet `navn`. 615 tester OK.
- Verifisering: `makemigrations --check` gir «No changes detected». `migrate` og `seed_testdata` er kjørt på den lokale databasen, og testbrukerens notater heter «html-struktur-og-semantikk», «universell-utforming» og «javascript-og-dom».

## Review Triage Log

- Reviewlagene i step-04 (underagenter) ble ikke startet. Brukeren har ikke bedt om underagenter, så reviewen ble gjort her mot diffen.
- Sjekket: ingen mal eller view leser `originalnavn` lenger (grep). `{{ notat }}` brukes ikke i malene, så `__str__` påvirker bare admin og logger. Ingen funn.
- Sjekket: `gi_nytt_navn` er eneste sted som skriver `navn` etter opprettelsen (AD-1), og `endre_notatnavn` henter notatet med `hent_egen` (AD-8). Ingen funn.
- low (avvist): `id_navn` brukes både av skjemaet på S4 og på S7, men de står aldri på samme side. Ingen konflikt.

