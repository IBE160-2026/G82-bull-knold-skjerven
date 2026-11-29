# Review: adversariell (Update 29.11.2026)

**Verdikt:** Tre steder der to enheter kan følge AD-ene og likevel bygge inkompatibelt. Alle tre er rettet i spinen. Ingen kritiske funn står igjen.

1. **Låsen på «Øv på feil» uten omfang (høy, rettet i AD-16).** Én enhet kunne låse emneknappen når det fantes en påbegynt øving på et notat, mens en annen ikke gjorde det. Låsen og fortsettelsen gjelder nå per omfang.
2. **Kode som bruker `okt.notat` direkte (høy, rettet i AD-6).** Brødsmuler, «Tilbake til notatet», kortene under «Fortsett der du slapp» og sidetitler bruker i dag `okt.notat`, som er tom for emneøving. En enhet kunne vise emnet og en annen krasje eller vise feil. Regelen er nå at koden bruker omfanget.
3. **`forste_ubesvarte` når alle er besvart (middels, rettet i AD-16).** Funksjonen gir i dag 1. «Fortsett» skal gå til S10, så én enhet kunne endre funksjonen mens en annen beholdt 1 i teksten «spørsmål N av M». Funksjonen gir nå `None`, og både lenken og teksten bruker den.

**Sjekket uten funn:**
- **To åpne øvinger med samme spørsmål (emne og notat):** begge leveres via `lever_okt` og `registrer_svar`. At svar fra begge teller mot «to riktige på rad», er i tråd med FR-23.
- **Antall i feilbanken for emnet:** summen per notat og `apne_rader(emne).count()` gir samme tall, fordi hver rad hører til ett notat.
- **Dekningsgrad med svar fra emneøving:** `Svar → Sporsmal → Quiz → Notat` gir rett notat og nivå.
- **Sletting av emne:** `Okt.emne` får cascade, og AD-14 er uendret.
