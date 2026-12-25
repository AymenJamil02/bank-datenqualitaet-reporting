"""Tests für die Prüfregeln. Alle Zeilen hier sind erfundene TESTDATEN."""

import pandas as pd

from einstellungen import (
    DOPPELTE_ZEILE, FALSCHER_DATENTYP, FEHLENDE_SPALTE, LEERER_WERT,
    UNGUELTIGE_KATEGORIE, UNPLAUSIBLER_WERT, WIDERSPRUCH,
)
from pruefen import pruefe_daten, zaehle_unbekannt

# TESTDATEN: eine gültige Zeile, die jeder Test an einer Stelle verändert
GUELTIG = {
    "age": "40", "job": "technician", "marital": "single", "education": "secondary",
    "default": "no", "balance": "500", "housing": "yes", "loan": "no",
    "contact": "cellular", "day": "15", "month": "may", "duration": "120",
    "campaign": "1", "pdays": "-1", "previous": "0", "poutcome": "unknown", "y": "no",
}


def tabelle(*aenderungen):
    """Baut eine Tabelle: je Änderung eine Zeile, beginnend bei Zeile 2."""
    zeilen = [{**GUELTIG, **aenderung} for aenderung in aenderungen]
    return pd.DataFrame(zeilen, index=range(2, len(zeilen) + 2))


def gemeldet(daten):
    """Prüft die Tabelle und gibt (Zeile, Spalte, Fehlerart) je Meldung zurück."""
    _, fehler = pruefe_daten(daten)
    return [(f["zeile"], f["spalte"], f["fehlerart"]) for f in fehler]


def test_negativer_kontostand_und_unknown_sind_kein_fehler():
    daten = tabelle({"balance": "-300"}, {"job": "unknown"})
    gueltig, fehler = pruefe_daten(daten)
    assert fehler == []
    assert len(gueltig) == 2
    assert zaehle_unbekannt(daten)["job"] == 1


def test_leere_werte_und_falsche_datentypen():
    daten = tabelle({"job": ""}, {"balance": " "}, {"age": "vierzig"}, {"duration": "12,5"})
    assert sorted(gemeldet(daten)) == [
        (2, "job", LEERER_WERT),
        (3, "balance", LEERER_WERT),
        (4, "age", FALSCHER_DATENTYP),
        (5, "duration", FALSCHER_DATENTYP),
    ]


def test_ungueltige_kategorie():
    daten = tabelle({"marital": "maried"}, {"month": "MAY"}, {})
    assert gemeldet(daten) == [
        (2, "marital", UNGUELTIGE_KATEGORIE),
        (3, "month", UNGUELTIGE_KATEGORIE),
    ]


def test_unplausibles_alter_und_unmoegliches_datum():
    daten = tabelle(
        {"age": "17"}, {"age": "18"}, {"age": "100"}, {"age": "101"},
        {"day": "31", "month": "apr"},      # gibt es nicht
        {"day": "29", "month": "feb"},      # erlaubt, weil das Jahr fehlt
        {"day": "30", "month": "feb"},      # gibt es nicht
    )
    assert gemeldet(daten) == [
        (2, "age", UNPLAUSIBLER_WERT),
        (5, "age", UNPLAUSIBLER_WERT),
        (6, "day, month", UNPLAUSIBLER_WERT),
        (8, "day, month", UNPLAUSIBLER_WERT),
    ]


def test_widersprueche_zwischen_spalten():
    daten = tabelle(
        {"pdays": "-1", "previous": "3"},
        {"pdays": "90", "previous": "0", "poutcome": "failure"},
        {"pdays": "-1", "poutcome": "success"},
        {"duration": "0", "y": "yes"},
        {"pdays": "90", "previous": "2", "poutcome": "failure"},    # passt zusammen
    )
    assert [(zeile, art) for zeile, _, art in gemeldet(daten)] == [
        (2, WIDERSPRUCH), (3, WIDERSPRUCH), (4, WIDERSPRUCH), (5, WIDERSPRUCH),
    ]


def test_doppelte_zeile_erste_bleibt_gueltig():
    daten = tabelle({}, {"age": "50"}, {})
    gueltig, _ = pruefe_daten(daten)
    assert gemeldet(daten) == [(4, "alle", DOPPELTE_ZEILE)]
    assert list(gueltig.index) == [2, 3]


def test_fehlende_spalte_lehnt_die_ganze_lieferung_ab():
    daten = tabelle({}, {"age": "50"}).drop(columns="balance")
    gueltig, _ = pruefe_daten(daten)
    assert gemeldet(daten) == [(None, "balance", FEHLENDE_SPALTE)]
    assert len(gueltig) == 0
