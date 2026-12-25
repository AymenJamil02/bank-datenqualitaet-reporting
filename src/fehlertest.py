"""Schritt 5: Messen, wie gut die Prüfregeln eingebaute Fehler finden.

Ablauf:
1. Originaldaten prüfen und das Ergebnis festhalten.
2. In eine Kopie 100 Fehler einbauen: 5 Arten, je 20, fester Seed.
3. Die Kopie mit denselben Regeln prüfen und beides vergleichen.

Die Fehler sind typischen Eingabefehlern nachempfunden, nicht den Regeln.
Deshalb kann es vorkommen, dass ein Fehler nicht auffällt.
"""

import json
import random

import pandas as pd

from einstellungen import (
    FALSCHER_DATENTYP, FEHLERTEST_ORDNER, GRENZEN, KATEGORIEN, LEERER_WERT,
    LIEFERUNGEN, OUTPUT, SPALTEN, TAGE_IM_MONAT, UNGUELTIGE_KATEGORIE,
    UNPLAUSIBLER_WERT, WIDERSPRUCH,
)
from pruefen import lies_lieferung, pruefe_datei

SEED = 42
FEHLER_JE_ART = 20


# --- Die 5 Fehlerarten -------------------------------------------------
# Jede Funktion bekommt eine korrekte Zeile und den Zufallsgenerator.
# Sie gibt zurück, welche Spalte welchen neuen Wert bekommt.

def leerer_wert(zeile, zufall):
    return zufall.choice(SPALTEN), zufall.choice(["", " "])


def falscher_datentyp(zeile, zufall):
    return zufall.choice(list(GRENZEN)), zufall.choice(["abc", "n/a", "12,5", "3x"])


def ungueltige_kategorie(zeile, zufall):
    """Tippfehler: letzter Buchstabe fehlt, Großschreibung oder Leerzeichen."""
    spalte = zufall.choice(list(KATEGORIEN))
    wert = zeile[spalte]
    return spalte, zufall.choice([wert[:-1], wert.upper(), wert + " "])


def unplausibler_wert(zeile, zufall):
    """Eine Null zu viel oder ein Tag, den es im Monat nicht gibt."""
    return zufall.choice([
        ("age", zeile["age"] + "0"),
        ("duration", zeile["duration"] + "0"),
        ("campaign", zeile["campaign"] + "0"),
        ("day", str(TAGE_IM_MONAT[zeile["month"]] + 1)),
    ])


def widerspruch(zeile, zufall):
    """Ändert eine von mehreren Spalten, die zusammenpassen müssen."""
    if zeile["pdays"] == "-1":      # nie kontaktiert
        moeglich = [("previous", "2"), ("poutcome", "success")]
    else:                           # schon früher kontaktiert
        moeglich = [("previous", "0"), ("pdays", "-1"), ("poutcome", "unknown")]
    if zeile["y"] == "yes":
        moeglich.append(("duration", "0"))
    return zufall.choice(moeglich)


FEHLER_BAUEN = {
    LEERER_WERT: leerer_wert,
    FALSCHER_DATENTYP: falscher_datentyp,
    UNGUELTIGE_KATEGORIE: ungueltige_kategorie,
    UNPLAUSIBLER_WERT: unplausibler_wert,
    WIDERSPRUCH: widerspruch,
}


# --- Ablauf ------------------------------------------------------------

def pruefe_ordner(ordner):
    """Prüft alle Lieferungen. Ergebnis: Menge aus (Datei, Zeile, Fehlerart)."""
    meldungen = set()
    for pfad in sorted(ordner.glob("*.csv")):
        _, _, fehler = pruefe_datei(pfad)
        for eintrag in fehler:
            meldungen.add((pfad.name, eintrag["zeile"], eintrag["fehlerart"]))
    return meldungen


def baue_fehler_ein(tabellen, gesperrt):
    """Verändert 100 zufällige Zeilen und gibt die Positionen zurück."""
    zufall = random.Random(SEED)
    alle_zeilen = [
        (datei, zeile) for datei, daten in tabellen.items()
        for zeile in daten.index if (datei, zeile) not in gesperrt
    ]
    # sample wählt jede Zeile höchstens einmal
    auswahl = zufall.sample(alle_zeilen, FEHLER_JE_ART * len(FEHLER_BAUEN))

    positionen = []
    for nummer, (datei, zeile) in enumerate(auswahl):
        fehlerart = list(FEHLER_BAUEN)[nummer // FEHLER_JE_ART]
        daten = tabellen[datei]
        spalte, neu = FEHLER_BAUEN[fehlerart](daten.loc[zeile], zufall)
        alt = daten.at[zeile, spalte]
        daten.at[zeile, spalte] = neu
        positionen.append({"datei": datei, "zeile": zeile, "spalte": spalte,
                           "fehlerart": fehlerart, "alter_wert": alt, "neuer_wert": neu})
    return positionen


def fehlertest():
    # 1. Originaldaten prüfen
    original = pruefe_ordner(LIEFERUNGEN)
    original_zeilen = {(datei, zeile) for datei, zeile, _ in original}

    # 2. Kopie anlegen und Fehler einbauen
    tabellen = {pfad.name: lies_lieferung(pfad)
                for pfad in sorted(LIEFERUNGEN.glob("*.csv"))}
    positionen = baue_fehler_ein(tabellen, gesperrt=original_zeilen)
    FEHLERTEST_ORDNER.mkdir(parents=True, exist_ok=True)
    for datei, daten in tabellen.items():
        daten.to_csv(FEHLERTEST_ORDNER / datei, sep=";", index=False, encoding="utf-8")

    # 3. Kopie prüfen. Gefunden heißt: richtige Zeile und richtige Fehlerart.
    meldungen = pruefe_ordner(FEHLERTEST_ORDNER)
    for position in positionen:
        gesucht = (position["datei"], position["zeile"], position["fehlerart"])
        position["gefunden"] = "ja" if gesucht in meldungen else "nein"

    gemeldete_zeilen = {(datei, zeile) for datei, zeile, _ in meldungen}
    veraenderte_zeilen = {(p["datei"], p["zeile"]) for p in positionen}
    zeilen_gesamt = sum(len(daten) for daten in tabellen.values())

    ergebnis = {
        "seed": SEED,
        "zeilen_gesamt": zeilen_gesamt,
        "original_gemeldete_zeilen": len(original_zeilen),
        "je_fehlerart": [
            {"fehlerart": art, "eingebaut": FEHLER_JE_ART,
             "gefunden": sum(p["fehlerart"] == art and p["gefunden"] == "ja"
                             for p in positionen)}
            for art in FEHLER_BAUEN
        ],
        # Korrekt = nicht verändert und auch im Original nicht gemeldet
        "korrekte_zeilen": zeilen_gesamt - len(veraenderte_zeilen) - len(original_zeilen),
        "fehlalarme": len(gemeldete_zeilen - veraenderte_zeilen - original_zeilen),
    }

    OUTPUT.mkdir(exist_ok=True)
    pd.DataFrame(positionen).to_csv(
        OUTPUT / "fehlertest_positionen.csv", sep=";", index=False, encoding="utf-8-sig")
    (OUTPUT / "fehlertest_ergebnis.json").write_text(
        json.dumps(ergebnis, ensure_ascii=False, indent=2), encoding="utf-8")

    for art in ergebnis["je_fehlerart"]:
        print(f"   {art['fehlerart']}: {art['gefunden']} von {art['eingebaut']} gefunden")
    print(f"   Fehlalarme: {ergebnis['fehlalarme']} von {ergebnis['korrekte_zeilen']} "
          "korrekten Zeilen")
    return ergebnis


if __name__ == "__main__":
    fehlertest()
