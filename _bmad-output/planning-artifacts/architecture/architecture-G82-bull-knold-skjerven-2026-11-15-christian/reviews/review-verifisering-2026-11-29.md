# Review: verifisering (Update 29.11.2026)

**Verdikt:** Ingen funn. Oppdateringen tar ikke inn ny teknologi, nye pakker eller nye versjoner.

- **Constraints:** `CheckConstraint(condition=…)` og betingede `UniqueConstraint` med `notat__isnull=True` bruker de samme Django-API-ene som `studier/models.py` allerede bruker (Django ≥ 5.2.19, < 6). Sjekket mot koden.
- **`TESTMODUS_FORSINKELSE`:** en ny innstilling som leses av `ki`, på samme måte som `TESTMODUS`. Krever ingen avhengighet.
- **Stack-tabellen:** uendret.
