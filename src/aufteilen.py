"""Schritt 2: Rohdaten der Reihe nach in 10 Lieferungen aufteilen.

Jede Datei steht für eine tägliche Lieferung. Die Zeilen werden als Text
kopiert, damit die Werte genau so bleiben wie in der Quelle.
"""

from einstellungen import (
    ANZAHL_LIEFERUNGEN, ERWARTETE_ZEILEN, LIEFERUNGEN, ROHDATEI, SPALTEN,
)


def lies_rohdatei():
    """Liest die Rohdatei und prüft Spalten und Zeilenzahl."""
    # newline="" lässt die Zeilenenden unverändert
    with open(ROHDATEI, encoding="utf-8", newline="") as datei:
        kopfzeile, *zeilen = datei.readlines()

    gefundene_spalten = [name.strip().strip('"') for name in kopfzeile.split(";")]
    if gefundene_spalten != SPALTEN:
        raise ValueError(f"Unerwartete Spalten in der Rohdatei: {gefundene_spalten}")
    if len(zeilen) != ERWARTETE_ZEILEN:
        raise ValueError(f"{ERWARTETE_ZEILEN} Zeilen erwartet, {len(zeilen)} gefunden")
    return kopfzeile, zeilen


def aufteilen():
    """Schreibt die Dateien lieferung_01.csv bis lieferung_10.csv."""
    kopfzeile, zeilen = lies_rohdatei()
    LIEFERUNGEN.mkdir(parents=True, exist_ok=True)

    # 45.211 geht nicht durch 10 auf: Die ersten Dateien bekommen eine Zeile mehr.
    groesse, rest = divmod(len(zeilen), ANZAHL_LIEFERUNGEN)
    start = 0
    for nummer in range(1, ANZAHL_LIEFERUNGEN + 1):
        ende = start + groesse + (1 if nummer <= rest else 0)
        pfad = LIEFERUNGEN / f"lieferung_{nummer:02d}.csv"
        with open(pfad, "w", encoding="utf-8", newline="") as datei:
            datei.writelines([kopfzeile] + zeilen[start:ende])
        start = ende
    print(f"{len(zeilen)} Zeilen auf {ANZAHL_LIEFERUNGEN} Lieferungen verteilt.")


if __name__ == "__main__":
    aufteilen()
