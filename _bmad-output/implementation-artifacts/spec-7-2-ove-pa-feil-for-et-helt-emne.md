---
title: 'Story 7.2: Øve på feil for et helt emne'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: '58662eb3ab064c77bda871cc9aadc77b26167506'
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-7-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** «Øv på feil» kan bare startes for ett notat. Før eksamen vil studenten repetere feilene fra alle notatene i et emne i én økt (MAG-08). Gruppa avgjorde i D2 at øving kan gjelde et notat eller et emne, og i D4 C at knappen på resultatsiden gjelder det samme som økten som ble levert (FR-22, FR-23, AD-6, AD-8, AD-16).

**Approach:** `Okt` får `emne` (alltid satt, og eierstien), og `notat` kan være tom ved øving for et emne. Feilbanken og øktene får et omfang, notat eller emne: `apne_rader(omfang)` og `start_eller_fortsett_okt(emne=…)`. S4 får «Øv på feil (N)» for emnet (POST `/emner/<id>/ov/`). Sidene i økten (S9, S10, S12, meldesiden) og «Fortsett der du slapp» viser emnet når økten ikke har notat. Resultatsiden har da «Tilbake til emnet» og en «Øv på feil (N)» for emnet.

## Boundaries & Constraints

**Always:** Telleren N og innholdet i en ny økt kommer fra den samme `apne_rader(omfang)`, uten meldte spørsmål og sortert på når raden ble opprettet. Høyst én påbegynt øving per notat og høyst én per emne (med tom `notat`), sikret med betingede `UniqueConstraint`. `CheckConstraint`: `quiz` satt ⇔ `type=forsok`, og `notat` tom ⇒ `type=oving`. Når `notat` er satt, er `emne` lik `notat.emne`. Kode som trenger det en økt hører til, bruker omfanget, aldri `okt.notat` alene. En påbegynt øving på et notat påvirker ikke knappen for emnet, og omvendt. Andres emne gir 404. Uten JavaScript.

**Never:** Ingen øving per quiz (CHR-06 er avvist). Ingen endring i feilbankregelen (AD-2, AD-3), leveringen eller dekningsgraden. Ingen «Øv på feil» i menyen eller på S3.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Knapp på S4 | 2 åpne rader i notat A, 1 i B, 1 meldt | «Øv på feil (3)» | N/A |
| Start for emnet | POST `/emner/<id>/ov/` | ny `Okt` (`oving`, `emne` satt, `notat` tom), innhold = de 3 radene, eldste først | N/A |
| Fortsett | påbegynt øving for emnet, POST igjen | samme økt, til første ubesvarte (eller S10) | N/A |
| Tom feilbank | ingen åpne rader, ingen påbegynt | knappen er låst med «Ingen spørsmål i feilbanken», POST gir redirect til S4 | ingen økt |
| Uavhengige omfang | påbegynt øving for notat A | knappen for emnet er fortsatt «Øv på feil (N)», og en ny emneøving kan startes | N/A |
| Resultat etter emneøving | levert emneøving med 1 rad igjen | «Øv på feil (1)» poster til emnet, «Tilbake til emnet», «Avslutt», ingen «Ta på nytt» | N/A |
| Sider i økten | S9, S10, S12 og meldesiden for emneøving | tittel og brødsmuler viser emnet, «Tilbake» går til emnet | N/A |
| S3 | påbegynt emneøving | kortet viser «Øv på feil, N spørsmål» og «{emne} · alle notater · …» | N/A |
| Andres emne | POST til annen brukers emne | 404 | ingenting lages |
| Migrering | eksisterende økter | `emne` = `notat.emne` | N/A |

</frozen-after-approval>

## Code Map

- `studier/models.py` -- `Okt` (linje ~205): nytt `emne` FK (CASCADE, `related_name="okter"`), `notat` får `null=True, blank=True`. Constraints som over. `save()` setter `emne` fra `notat` når det mangler, så tester og seed som lager `Okt` direkte, fortsatt virker.
- `studier/migrations/0003_okt_emne.py` -- ny: `AddField` (nullbar), `RunPython` som fyller `emne` fra `notat.emne`, `AlterField` til påkrevd, `AlterField` for `notat`, og de nye constraints.
- `studier/tilgang.py` -- `Okt: "emne__eier"`, `Svar: "okt__emne__eier"`.
- `studier/services/feilbank.py` -- `apne_rader(omfang)` tar `Notat` eller `Emne`.
- `studier/services/okter.py` -- `start_eller_fortsett_okt(quiz=None, *, notat=None, emne=None)` med nøyaktig én. `_pabegynt_oving` og `_lag_oving_innhold` tar omfanget. `emne` settes på alle nye økter.
- `studier/views.py` -- `_ov_knapp(omfang, bruker)` gir også `url`. Ny `ov_pa_feil_emne`. `_vis_emne` sender `ov` til S4. `_sporsmal`, `_vis_lever`, `resultat` og `meld` bruker `okt.emne` og omfanget: `omfang_navn` til titler, `_emne_kontekst(okt.emne, …, notat=okt.notat)` og `feilbank_tom` for omfanget.
- `studier/urls.py` -- `emner/<int:pk>/ov/` → `ov_pa_feil_emne`.
- `farequiz/views.py` -- `_fortsett_rader`: `select_related("quiz", "notat", "emne")`, emnet fra `okt.emne`, og «alle notater» når `notat` er tom.
- `templates/studier/_ov_pa_feil.html` -- `action` fra `ov.url` i stedet for `notat.pk`.
- `templates/studier/emne.html` -- seksjonen «Øv på feil» over «Notater og quizer» når emnet har notater, med teksten «Øv på feilene fra alle notatene i emnet.»
- `templates/studier/sporsmal.html`, `lever.html`, `resultat.html`, `meld.html` -- titlene bruker `omfang_navn`. `resultat.html`: «Tilbake til notatet» eller «Tilbake til emnet».
- Testene -- ny `studier/tests/test_oving_emne.py` for matrisen. `test_tilgang_urler` får oppsett for den nye URL-en.

## Tasks & Acceptance

**Execution:**
- [x] `studier/models.py`, `studier/migrations/0003_okt_emne.py`, `studier/tilgang.py` -- modell, migrering og eiersti -- AD-6, AD-8.
- [x] `studier/services/feilbank.py`, `studier/services/okter.py` -- omfang -- AD-16.
- [x] `studier/views.py`, `studier/urls.py`, `farequiz/views.py` -- view, URL og visning av omfanget -- FR-22, D4 C.
- [x] Malene -- knappen på S4, titler og «Tilbake til emnet» -- FR-22.
- [x] `studier/tests/test_oving_emne.py` -- én test per rad i matrisen.
- [x] De eksisterende testene -- tilpass der de forutsetter at `Okt.notat` alltid er satt.

**Acceptance Criteria:**
- Given eksisterende data, when migreringen kjøres, then har alle økter `emne`, og ingen sider eller tester endrer oppførsel for øving per notat.
- Given en levert emneøving, when S12 vises, then er knappene som i D4: «Øv på feil (N)» for emnet, «Tilbake til emnet» og «Avslutt».

## Design Notes

Omfanget er bare et objekt (`Notat` eller `Emne`). Ingen ny klasse. Helperen `_omfang(okt)` gir `okt.notat or okt.emne`. `save()`-reserven i `Okt` bryter ikke AD-6: `start_eller_fortsett_okt` setter fortsatt `emne` selv, og reserven gir bare samme verdi for kode som lager `Okt` direkte (tester og seed).

## Verification

**Commands:**
- `uv run python manage.py makemigrations --check --dry-run` -- expected: «No changes detected».
- `uv run python manage.py test` -- expected: alle tester OK.
- `uv run python manage.py migrate` og `seed_testdata` -- expected: kjører uten feil lokalt.

## Implementation Notes

- Implementert direkte i økta, ikke med en underagent: brukeren har ikke bedt om underagenter.
- `studier/models.py`: `Okt.emne` (CASCADE) og `notat` nullbar, med `CheckConstraint` `okt_uten_notat_bare_for_oving` og `UniqueConstraint` `okt_en_pabegynt_oving_per_emne` (betingelse `notat__isnull=True`). `save()` setter `emne` fra `notat` når det mangler. Migrering `0003_okt_emne` med `fyll_emne`.
- `studier/tilgang.py`: `Okt: emne__eier`, `Svar: okt__emne__eier`.
- `studier/services/feilbank.py`: `apne_rader(omfang)` filtrerer på `sporsmal__quiz__notat__emne` for et `Emne`.
- `studier/services/okter.py`: `start_eller_fortsett_okt(quiz=None, *, notat=None, emne=None)` setter `emne_id` på alle nye økter. Nye hjelpere: `omfang_filter(omfang)` (filteret for påbegynt øving med samme omfang) og `okt_omfang(okt)`. Hjelperen heter `okt_omfang` og ikke `omfang`, så den ikke kolliderer med parameternavnene.
- `studier/views.py`: `_ov_knapp(omfang, bruker)` gir også `url`. Ny `ov_pa_feil_emne`. Ny `_okt_kontekst(okt, siste)` gir `notat`, `omfang_navn` og Tilbake/brødsmuler for S9, S10, S12 og meldesiden. `feilbank_tom` på S12 bruker radene i omfanget. S4 får `ov` for emnet.
- Malene: `_ov_pa_feil.html` poster til `ov.url`. S4 har seksjonen «Øv på feil» over «Notater og quizer» når emnet har notater. Titlene på S9/S10/S12/meld bruker `omfang_navn`. S12 har «Tilbake til emnet» når økten ikke har notat.
- `farequiz/views.py`: «Fortsett der du slapp» bruker `okt.emne` og «alle notater» ved øving for et emne.
- Testene: ny `studier/tests/test_oving_emne.py` (14 tester, alle radene i matrisen pluss constraints, `save()`-reserven og migreringsfunksjonen). `test_tilgang_urler` har fått oppsett for `studier:ov_pa_feil_emne`. Ingen andre tester måtte endres, takket være `save()`-reserven. 629 tester OK.
- Verifisering: `makemigrations --check` gir «No changes detected». `migrate` og `seed_testdata` er kjørt lokalt, og alle 5 økter har `emne`.

## Review Triage Log

- Reviewlagene i step-04 (underagenter) ble ikke startet. Brukeren har ikke bedt om underagenter, så reviewen ble gjort her mot diffen.
- Sjekket: ingen kode leser `okt.notat` uten å tåle `None` (grep: `_okt_kontekst`, `okt_omfang` og `_fortsett_rader` sjekker `notat_id`). Historikken og quizkortene filtrerer på `type=forsok` og `notat=…`, så de er uendret. Ingen funn.
- Sjekket: `egne(Okt, …)` og `egne(Svar, …)` går nå via `emne__eier`, så en emneøving uten notat fortsatt bare er synlig for eieren (`test_andres_emne_gir_404`, `test_tilgang_urler`). Ingen funn.
- low (avvist): `antall_apne_per_notat` på S4 og telleren for emnet gjør to spørringer på de samme radene. Én spørring ekstra per S4, uten betydning for testbrukerens datamengde.
- maybe-false (utsatt): axe-testene i nettleseren (`--tag nettleser`) er ikke kjørt, fordi Chromium for Playwright ikke er installert. De bør kjøres før levering for den nye seksjonen på S4.

