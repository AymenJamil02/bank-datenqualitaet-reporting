"""Zentrale Einstellungen: Pfade, Spalten, erlaubte Werte und Grenzen."""

from pathlib import Path

# --- Pfade -------------------------------------------------------------
PROJEKT = Path(__file__).resolve().parent.parent
ROHDATEI = PROJEKT / "data" / "roh" / "bank-full.csv"
LIEFERUNGEN = PROJEKT / "data" / "lieferungen"
FEHLERTEST_ORDNER = PROJEKT / "data" / "fehlertest"
OUTPUT = PROJEKT / "output"
DATENBANK = OUTPUT / "bankdaten.db"
SCHEMA_SQL = PROJEKT / "sql" / "schema.sql"
KENNZAHLEN_SQL = PROJEKT / "sql" / "kennzahlen.sql"

# --- Datenquelle -------------------------------------------------------
QUELLE_SEITE = "https://archive.ics.uci.edu/dataset/222/bank+marketing"
QUELLE_ZIP = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
ERWARTETE_ZEILEN = 45211
ANZAHL_LIEFERUNGEN = 10

# --- Erlaubte Werte je Kategorie-Spalte --------------------------------
# „unknown“ ist laut Quelle ein erlaubter Wert und wird nur gezählt.
KATEGORIEN = {
    "job": {
        "admin.", "blue-collar", "entrepreneur", "housemaid", "management",
        "retired", "self-employed", "services", "student", "technician",
        "unemployed", "unknown",
    },
    "marital": {"divorced", "married", "single"},
    "education": {"primary", "secondary", "tertiary", "unknown"},
    "default": {"yes", "no"},
    "housing": {"yes", "no"},
    "loan": {"yes", "no"},
    "contact": {"cellular", "telephone", "unknown"},
    "month": {"jan", "feb", "mar", "apr", "may", "jun",
              "jul", "aug", "sep", "oct", "nov", "dec"},
    "poutcome": {"failure", "other", "success", "unknown"},
    "y": {"yes", "no"},
}

# --- Zahlenspalten mit kleinstem und größtem plausiblen Wert -----------
# None = keine Grenze. Der Kontostand (balance) darf negativ sein.
GRENZEN = {
    "age": (18, 100),        # Alter in Jahren
    "balance": (None, None),  # durchschnittlicher Kontostand im Jahr in Euro
    "day": (1, 31),          # Tag im Monat
    "duration": (0, 7200),   # Gesprächsdauer in Sekunden, höchstens 2 Stunden
    "campaign": (1, 100),    # Kontakte in dieser Kampagne
    "pdays": (-1, 3650),     # Tage seit letztem Kontakt, -1 = nie kontaktiert
    "previous": (0, 100),    # Kontakte vor dieser Kampagne
}

# Der Datensatz enthält kein Jahr. Deshalb ist der 29. Februar erlaubt.
TAGE_IM_MONAT = {
    "jan": 31, "feb": 29, "mar": 31, "apr": 30, "may": 31, "jun": 30,
    "jul": 31, "aug": 31, "sep": 30, "oct": 31, "nov": 30, "dec": 31,
}

# Alle 17 Spalten in der Reihenfolge der Quelldatei
SPALTEN = [
    "age", "job", "marital", "education", "default", "balance", "housing",
    "loan", "contact", "day", "month", "duration", "campaign", "pdays",
    "previous", "poutcome", "y",
]

# --- Namen der Fehlerarten ---------------------------------------------
DATEI_UNLESBAR = "Datei nicht lesbar"
FEHLENDE_SPALTE = "Fehlende Spalte"
LEERER_WERT = "Leerer Wert"
FALSCHER_DATENTYP = "Falscher Datentyp"
DOPPELTE_ZEILE = "Doppelte Zeile"
UNGUELTIGE_KATEGORIE = "Ungültige Kategorie"
UNPLAUSIBLER_WERT = "Unplausibler Wert"
WIDERSPRUCH = "Widerspruch"

FEHLERARTEN = [
    DATEI_UNLESBAR, FEHLENDE_SPALTE, LEERER_WERT, FALSCHER_DATENTYP,
    DOPPELTE_ZEILE, UNGUELTIGE_KATEGORIE, UNPLAUSIBLER_WERT, WIDERSPRUCH,
]
