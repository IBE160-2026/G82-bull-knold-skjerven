---
title: 'S4 uten synlig overskrift «Notater og quizer»'
type: 'feature'
created: '2026-12-03'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** På emnesiden (S4) står emnenavnet som h1, og rett under står h2-en «Notater og quizer», som ser nesten lik ut. Appen inneholder ikke annet enn notater og quizer, så overskriften gjør siden mer uklar og sier ingenting nytt (tilbakemelding fra Magnus 3.12, endrer CHR-04 og SAM-08).

**Approach:** Overskriften fjernes visuelt, men blir stående i HTML-en som `sr-only`. Da beholder skjermleserbrukere den samme overskriftsstrukturen (h1, h2 «Notater og quizer», h2 «Øv på feil»), som var grunnen til CHR-04. Rekkefølgen fra SAM-08 er uendret.

</frozen-after-approval>

## Implementation Notes

- `templates/studier/emne.html`: h2 «Notater og quizer» har `sr-only` og `id="notater-overskrift"`. «Last opp notat» og lista (eller den tomme tilstanden) ligger i `<section aria-labelledby="notater-overskrift">`, som «Øv på feil». Kommentaren øverst forklarer hvorfor.
- Testene: `test_endre_navn.py` (tomt emne) og `test_oving_emne.py` (emne med notater) sjekker med regex at h2-en er `sr-only` og står før lista og «Øv på feil», og at den synlige stilen (`text-lg`) er borte.
- `manuell-test/test_feedback_samlet.md`: CHR-04 og SAM-08 er merket med endringen fra 3.12.
- Ingen ny CSS: `sr-only` finnes alt i `static/css/app.css`.

## Review Triage Log

Blind Hunter, 7 funn:
- **Kommentaren øverst i malen er utdatert:** low, patch. Forklaringen er lagt inn.
- **CHR-04 og SAM-08 i den samlede fila beskriver en synlig overskrift:** low, patch. Begge er oppdatert.
- **Testen sjekker eksakt HTML:** low, patch. Byttet til regex.
- **Overskriften er ikke knyttet til innholdet:** low, patch. `section` med `aria-labelledby`, som «Øv på feil».
- **Ingen test med notater:** low, patch. Lagt til i `test_oving_emne.py`.
- **Testen ligger i `test_endre_navn.py`:** low, avvist. Flytting er kosmetisk. Docstringen sier nå «tilbakemelding fra Magnus 3.12».
- **Avstandene er ikke sjekket:** low, avvist her. Dekkes av UI-løkka som kjøres etter denne specen. `dl` har `mb-6` og h1 har `mb-4`, så knappen står ikke klistret.

