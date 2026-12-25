"""Test für das Laden in SQLite. Alle Zeilen hier sind erfundene TESTDATEN."""

import shutil

from datenbank import lade_lieferung, verbinde
from einstellungen import SPALTEN

# TESTDATEN: eine gültige und eine fehlerhafte Zeile (Alter 400)
TESTDATEN = ";".join(SPALTEN) + """
40;technician;single;secondary;no;500;yes;no;cellular;15;may;120;1;-1;0;unknown;no
400;services;married;primary;no;-20;no;no;unknown;3;jun;60;2;-1;0;unknown;yes
"""


def test_gleiche_lieferung_wird_nicht_doppelt_geladen(tmp_path):
    pfad = tmp_path / "test_lieferung.csv"
    pfad.write_text(TESTDATEN, encoding="utf-8")
    kopie = tmp_path / "anderer_name.csv"
    shutil.copy(pfad, kopie)

    verbindung = verbinde(tmp_path / "test.db")
    ergebnisse = [
        lade_lieferung(verbindung, pfad),
        lade_lieferung(verbindung, pfad),       # noch einmal
        lade_lieferung(verbindung, kopie),      # gleicher Inhalt, neuer Name
    ]
    anzahl = [verbindung.execute(f"SELECT COUNT(*) FROM {tabelle}").fetchone()[0]
              for tabelle in ("lieferungen", "kontakte", "fehler")]
    verbindung.close()

    assert ergebnisse == ["geladen", "übersprungen", "übersprungen"]
    assert anzahl == [1, 1, 1]
