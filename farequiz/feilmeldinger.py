"""
Feiltekster og andre meldinger til brukeren. Én kilde for tekstene.

Norsk bokmål, du-form, kort og saklig, uten utropstegn (EXPERIENCE.md).
"""

# Konto og innlogging (FR-1, FR-2).
EPOST_FINNES = "Det finnes allerede en konto med denne e-posten."
UGYLDIG_EPOST = "Skriv inn en gyldig e-postadresse."
FOR_KORT_PASSORD = "Passordet må ha minst 8 tegn."
FEIL_INNLOGGING = "Feil e-post eller passord."
OKT_UTLOPT = "Du er logget ut. Logg inn igjen for å fortsette."

# Kontosiden S17 og S18 (FR-37, FR-38).
SKRIV_PASSORDET = "Skriv inn det nåværende passordet."
FEIL_NAVAERENDE_PASSORD = "Det nåværende passordet er feil."
GJENTA_PASSORDET = "Skriv det nye passordet en gang til."
SKRIV_NYTT_PASSORD = "Skriv inn et nytt passord."
SAMME_PASSORD = "Det nye passordet må være forskjellig fra det nåværende."
TESTBRUKER_LAST = "Testbrukeren kan ikke endre passord eller slettes."
PASSORDENE_ULIKE = "De to nye passordene er ikke like."
PASSORD_ENDRET = "Passordet er endret."
SLETT_SKRIV_PASSORDET = "Skriv inn passordet ditt for å slette kontoen."
SLETT_FEIL_PASSORD = "Passordet er feil. Kontoen er ikke slettet."
KONTO_SLETTET = "Kontoen er slettet."

# Emner (FR-4).
NAVN_TOMT = "Navnet kan ikke være tomt."
NAVN_TATT = "Du har allerede et emne med dette navnet."
NAVN_FOR_LANGT = "Navnet kan være høyst 100 tegn."

# Opplasting av notat (FR-8).
VELG_FIL = "Velg en fil først."
FIL_FOR_STOR = "Filen er over 50 MB. Velg en mindre fil."
FIL_FEIL_FORMAT = "Formatet støttes ikke. Bruk PDF, DOCX, TXT, PPTX, JPG eller PNG."
FIL_TOM = "Filen er tom. Velg en annen fil."
OPPLASTING_AVBRUTT = "Opplastingen ble avbrutt. Filen er ikke lagret. Last opp på nytt."

# Opplasting av en ZIP-fil med flere notater (FR-33). Ingenting lagres ved disse feilene.
ZIP_FOR_STOR = "ZIP-filen er over 500 MB utpakket. Velg en mindre ZIP-fil."
ZIP_FOR_MANGE = "ZIP-filen har mer enn 50 filer. Del den opp i flere ZIP-filer."
ZIP_FOR_MANGE_OPPFORINGER = (
    "ZIP-filen har mer enn 1000 filer og mapper. Del den opp i flere ZIP-filer."
)
ZIP_ODELAGT = "ZIP-filen kan ikke åpnes. Lag den på nytt og last opp igjen."
ZIP_INGEN_GYLDIGE = (
    "ZIP-filen har ingen filer som kan brukes. "
    "Bruk PDF, DOCX, TXT, PPTX, JPG eller PNG på maks 50 MB."
)
# Grunnen ved hver fil som hoppes over (FR-33).
ZIP_HOPPET_OVER = {
    "format": "formatet støttes ikke",
    "for_stor": "over 50 MB",
    "tom": "filen er tom",
    "ulesbar": "filen kan ikke leses",
}

# Lage quiz (FR-11–FR-14).
ANTALL_UGYLDIG = "Velg et antall fra 5 til 30."
# Feil under generering, én tekst per feilkode fra `ki` (FR-13, FR-15, AD-10).
GENERERING_FEIL = {
    "timeout": "Genereringen tok for lang tid. Filen er lagret, så du kan prøve igjen.",
    "format": "Klarte ikke å lage en gyldig quiz. Prøv igjen, eller velg færre spørsmål.",
    "api_feil": "KI-tjenesten svarte ikke. Prøv igjen.",
    "for_lite_innhold": (
        "Filen har for lite tekst til å lage en quiz. "
        "Last opp et notat med mer innhold."
    ),
    "for_stor": (
        "Filen er for stor til at KI-tjenesten kan lese den. "
        "Del opp notatet og last opp delene hver for seg."
    ),
    "api_nokkel": (
        "KI-tjenesten godtok ikke API-nøkkelen. "
        "Sjekk nøkkelen i .env, eller slå på testmodus."
    ),
}
FIL_ER_LAGRET = "Filen er lagret, så du trenger ikke laste den opp på nytt."
NOTAT_FINNES_IKKE = "Notatet finnes ikke lenger, så quizen ble ikke laget."
INGEN_SERVERKONTAKT = "Fikk ikke kontakt med serveren. Last inn siden på nytt."
# S9 når et svar avvises (spec 3.1).
SVAR_IKKE_LAGRET = "Svaret ble ikke lagret. Sjekk nettet og prøv igjen."
# S10 når spørsmål mangler svar (spec 3.3).
LEVER_HJELP = "Du kan levere når alle spørsmålene er besvart."


# Sammendraget på S7 og S8b (FR-36). Samme tekster som for quizer, unntatt der
# teksten nevner quizen.
SAMMENDRAG_FEIL = {
    **GENERERING_FEIL,
    "format": "Klarte ikke å lage et gyldig sammendrag. Prøv igjen.",
    "for_lite_innhold": (
        "Filen har for lite tekst til å lage et sammendrag. "
        "Last opp et notat med mer innhold."
    ),
}
SAMMENDRAG_FINNES_IKKE = "Notatet finnes ikke lenger, så sammendraget ble ikke laget."
TESTMODUS_SAMMENDRAG = (
    "Testmodus: sammendraget er laget av appen fra de første setningene i notatet, "
    "ikke av KI."
)


# Quizkort på S7 for quiz med `forhandslagret=True` (FR-27, UX-DR26).
TESTMODUS_FORHANDSLAGRET = (
    "Testmodus: denne quizen er laget fra et forhåndslagret testdokument, "
    "ikke fra filen din."
)


# `for_stor` for et bilde (JPG eller PNG). «Del opp notatet» passer ikke for ett bilde.
BILDE_FOR_STOR = "Bildet er for stort eller detaljert. Prøv et mindre bilde."
_BILDETYPER = frozenset({"jpg", "png"})


def generering_feilet(kode, filtype=""):
    """Teksten for feilkoden. Tom eller ukjent kode gir teksten for `api_feil`."""
    if kode == "for_stor" and filtype in _BILDETYPER:
        return BILDE_FOR_STOR
    return GENERERING_FEIL.get(kode or "", GENERERING_FEIL["api_feil"])


def sammendrag_feilet(kode, filtype=""):
    """Teksten for feilkoden til et sammendrag. Tom eller ukjent kode gir teksten for `api_feil`."""
    if kode == "for_stor" and filtype in _BILDETYPER:
        return BILDE_FOR_STOR
    return SAMMENDRAG_FEIL.get(kode or "", SAMMENDRAG_FEIL["api_feil"])
