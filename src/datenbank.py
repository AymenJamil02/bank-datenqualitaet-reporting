"""Schritt 3: Geprüfte Lieferungen in SQLite laden. Außerdem: Kennzahlen abfragen."""

import hashlib
import sqlite3
from datetime import datetime

import pandas as pd

from einstellungen import DATENBANK, KENNZAHLEN_SQL, SCHEMA_SQL, SPALTEN
from pruefen import pruefe_datei, zaehle_unbekannt


def verbinde(pfad=DATENBANK):
    """Öffnet die Datenbank und legt fehlende Tabellen an."""
    verbindung = sqlite3.connect(pfad)
    verbindung.execute("PRAGMA foreign_keys = ON")
    verbindung.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))
    return verbindung


def schon_geladen(verbindung, dateiname, pruefsumme):
    """Gleicher Inhalt oder schon geladener Dateiname: nicht noch einmal laden."""
    treffer = verbindung.execute(
        "SELECT 1 FROM lieferungen "
        "WHERE pruefsumme = ? OR (datei = ? AND status = 'geladen')",
        (pruefsumme, dateiname),
    ).fetchone()
    return treffer is not None


def lade_lieferung(verbindung, pfad):
    """Prüft eine Lieferung und speichert das Ergebnis.

    Rückgabe: „übersprungen“, „geladen“ oder „abgelehnt“.
    """
    # Die Prüfsumme ist wie ein Fingerabdruck des Dateiinhalts.
    pruefsumme = hashlib.sha256(pfad.read_bytes()).hexdigest()
    if schon_geladen(verbindung, pfad.name, pruefsumme):
        return "übersprungen"

    daten, gueltig, fehler = pruefe_datei(pfad)
    # Fehler ohne Zeilennummer betreffen die ganze Datei.
    abgelehnt = any(eintrag["zeile"] is None for eintrag in fehler)
    status = "abgelehnt" if abgelehnt else "geladen"

    # „with verbindung“ speichert alles zusammen oder bei einem Fehler nichts.
    with verbindung:
        lieferung_id = verbindung.execute(
            "INSERT INTO lieferungen (datei, pruefsumme, status, geladen_am,"
            " zeilen_gesamt, zeilen_gueltig, zeilen_fehlerhaft)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (pfad.name, pruefsumme, status,
             datetime.now().isoformat(sep=" ", timespec="seconds"),
             len(daten), len(gueltig), len(daten) - len(gueltig)),
        ).lastrowid

        # Spaltennamen in Anführungszeichen, weil "default" in SQL reserviert ist
        namen = ", ".join(f'"{spalte}"' for spalte in SPALTEN)
        platzhalter = ", ".join("?" for _ in range(len(SPALTEN) + 2))
        verbindung.executemany(
            f"INSERT INTO kontakte (lieferung_id, zeile, {namen}) VALUES ({platzhalter})",
            [(lieferung_id, *zeile) for zeile in gueltig.itertuples(name=None)],
        )
        verbindung.executemany(
            "INSERT INTO fehler VALUES (?, ?, ?, ?, ?, ?)",
            [(lieferung_id, eintrag["zeile"], eintrag["spalte"], eintrag["fehlerart"],
              eintrag["grund"], eintrag["wert"]) for eintrag in fehler],
        )
        verbindung.executemany(
            "INSERT INTO unbekannt VALUES (?, ?, ?)",
            [(lieferung_id, spalte, anzahl)
             for spalte, anzahl in zaehle_unbekannt(daten).items()],
        )
    return status


def lies_kennzahlen(verbindung):
    """Führt alle Abfragen aus kennzahlen.sql aus. Ergebnis: Name -> Tabelle."""
    text = KENNZAHLEN_SQL.read_text(encoding="utf-8")
    ergebnisse = {}
    for block in text.split("\n-- name: ")[1:]:
        name, abfrage = block.split("\n", 1)
        ergebnisse[name.strip()] = pd.read_sql_query(abfrage, verbindung)
    return ergebnisse


def lies_fehlerliste(verbindung):
    """Alle Fehler mit Dateiname, sortiert nach Datei und Zeile."""
    return pd.read_sql_query(
        "SELECT l.datei, f.zeile, f.spalte, f.fehlerart, f.grund, f.wert"
        " FROM fehler AS f JOIN lieferungen AS l ON l.id = f.lieferung_id"
        " ORDER BY l.datei, f.zeile, f.spalte",
        verbindung,
    )
