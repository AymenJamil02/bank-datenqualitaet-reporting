"""Schritt 3: Eine Lieferung mit festen Regeln prüfen.

Alle Werte werden zuerst als Text gelesen. So sieht die Prüfung genau das,
was in der Datei steht. Der Index der Tabelle ist die Zeilennummer in der
CSV-Datei (Zeile 1 ist die Kopfzeile, die Daten beginnen in Zeile 2).
"""

import warnings

import pandas as pd

from einstellungen import (
    DATEI_UNLESBAR, DOPPELTE_ZEILE, FALSCHER_DATENTYP, FEHLENDE_SPALTE,
    GRENZEN, KATEGORIEN, LEERER_WERT, SPALTEN, TAGE_IM_MONAT,
    UNGUELTIGE_KATEGORIE, UNPLAUSIBLER_WERT, WIDERSPRUCH,
)


def lies_lieferung(pfad):
    """Liest eine CSV-Datei als Text und setzt die Zeilennummer als Index."""
    with warnings.catch_warnings():
        # Bei zu vielen Feldern warnt pandas nur und schneidet Werte ab.
        # Das soll nicht still passieren, deshalb wird die Warnung zum Fehler.
        warnings.simplefilter("error", pd.errors.ParserWarning)
        daten = pd.read_csv(
            pfad, sep=";", dtype=str, encoding="utf-8",
            keep_default_na=False,    # leere Felder bleiben leerer Text
            skip_blank_lines=False,   # sonst stimmen die Zeilennummern nicht
            index_col=False,          # erste Spalte nie als Index verwenden
        )
    daten = daten.fillna("")          # zu kurze Zeilen auffüllen
    daten.index = range(2, len(daten) + 2)
    return daten


def melde(daten, maske, spalten, fehlerart, grund):
    """Macht aus jeder markierten Zeile einen Eintrag für die Fehlerliste."""
    eintraege = []
    for zeile, werte in daten.loc[maske, spalten].iterrows():
        if len(spalten) == 1:
            wert = werte.iloc[0]
        else:
            wert = ", ".join(f"{name}={inhalt}" for name, inhalt in werte.items())
        eintraege.append({
            "zeile": zeile, "spalte": ", ".join(spalten),
            "fehlerart": fehlerart, "grund": grund, "wert": wert,
        })
    return eintraege


def melde_datei(spalte, fehlerart, grund):
    """Eintrag für ein Problem, das die ganze Datei betrifft (ohne Zeile)."""
    return {"zeile": None, "spalte": spalte, "fehlerart": fehlerart,
            "grund": grund, "wert": ""}


def pruefe_spalten(daten):
    """Fehlende Spalten: Dann wird die ganze Lieferung abgelehnt."""
    return [
        melde_datei(spalte, FEHLENDE_SPALTE, "Spalte fehlt, Lieferung abgelehnt")
        for spalte in SPALTEN if spalte not in daten.columns
    ]


def pruefe_leere_werte(daten):
    fehler = []
    for spalte in SPALTEN:
        leer = daten[spalte].str.strip() == ""
        fehler += melde(daten, leer, [spalte], LEERER_WERT, "Wert fehlt")
    return fehler


def pruefe_datentypen(daten):
    """Zahlenspalten dürfen nur ganze Zahlen mit höchstens 15 Ziffern enthalten."""
    fehler = []
    for spalte in GRENZEN:
        leer = daten[spalte].str.strip() == ""      # wird schon gemeldet
        ganze_zahl = daten[spalte].str.fullmatch("-?[0-9]{1,15}")
        fehler += melde(daten, ~ganze_zahl & ~leer, [spalte],
                        FALSCHER_DATENTYP, "Keine ganze Zahl")
    return fehler


def pruefe_doppelte_zeilen(daten):
    """Gleich in allen 17 Spalten: Die erste Zeile bleibt, weitere sind doppelt."""
    fehler = []
    for zeile in daten.index[daten[SPALTEN].duplicated()]:
        fehler.append({
            "zeile": zeile, "spalte": "alle", "fehlerart": DOPPELTE_ZEILE,
            "grund": "Zeile kommt in der Lieferung schon vor", "wert": "",
        })
    return fehler


def pruefe_kategorien(daten):
    fehler = []
    for spalte, erlaubt in KATEGORIEN.items():
        leer = daten[spalte].str.strip() == ""      # wird schon gemeldet
        ungueltig = ~daten[spalte].isin(erlaubt) & ~leer
        fehler += melde(daten, ungueltig, [spalte],
                        UNGUELTIGE_KATEGORIE, "Wert steht nicht in der Liste")
    return fehler


def pruefe_grenzen(daten, zahlen):
    """Zahlen außerhalb der Grenzen und Tage, die es im Monat nicht gibt."""
    fehler = []
    for spalte, (kleinster, groesster) in GRENZEN.items():
        if kleinster is not None:
            fehler += melde(daten, zahlen[spalte] < kleinster, [spalte],
                            UNPLAUSIBLER_WERT, f"Kleiner als {kleinster}")
        if groesster is not None:
            fehler += melde(daten, zahlen[spalte] > groesster, [spalte],
                            UNPLAUSIBLER_WERT, f"Größer als {groesster}")

    # Zum Beispiel 31. April. Tage über 31 sind oben schon gemeldet.
    letzter_tag = daten["month"].map(TAGE_IM_MONAT)
    unmoeglich = (zahlen["day"] > letzter_tag) & (zahlen["day"] <= 31)
    fehler += melde(daten, unmoeglich, ["day", "month"],
                    UNPLAUSIBLER_WERT, "Dieses Datum gibt es nicht")
    return fehler


def pruefe_widersprueche(daten, zahlen):
    """Spalten, die sich gegenseitig ausschließen."""
    nie_kontaktiert = zahlen["pdays"] == -1
    schon_kontaktiert = zahlen["pdays"] >= 0
    altes_ergebnis = daten["poutcome"].isin({"failure", "other", "success"})

    fehler = melde(
        daten, nie_kontaktiert & (zahlen["previous"] > 0), ["pdays", "previous"],
        WIDERSPRUCH, "Nie kontaktiert, aber frühere Kontakte gezählt")
    fehler += melde(
        daten, schon_kontaktiert & (zahlen["previous"] == 0), ["pdays", "previous"],
        WIDERSPRUCH, "Früher kontaktiert, aber null frühere Kontakte")
    fehler += melde(
        daten, nie_kontaktiert & altes_ergebnis, ["pdays", "poutcome"],
        WIDERSPRUCH, "Nie kontaktiert, aber Ergebnis aus früherer Kampagne")
    fehler += melde(
        daten, (zahlen["duration"] == 0) & (daten["y"] == "yes"), ["duration", "y"],
        WIDERSPRUCH, "Abschluss ohne Gespräch (Dauer 0 Sekunden)")
    return fehler


def pruefe_daten(daten):
    """Wendet alle Regeln an. Gibt gültige Zeilen und Fehlerliste zurück."""
    fehler = pruefe_spalten(daten)
    if fehler:
        return daten.iloc[0:0], fehler      # keine Zeile wird übernommen

    # Text in Zahlen umwandeln. Was keine Zahl ist, wird zu NaN und löst
    # bei den Vergleichen mit <, > und == keine weitere Meldung aus.
    zahlen = daten[list(GRENZEN)].apply(pd.to_numeric, errors="coerce")

    fehler += pruefe_leere_werte(daten)
    fehler += pruefe_datentypen(daten)
    fehler += pruefe_doppelte_zeilen(daten)
    fehler += pruefe_kategorien(daten)
    fehler += pruefe_grenzen(daten, zahlen)
    fehler += pruefe_widersprueche(daten, zahlen)

    fehlerhafte_zeilen = {eintrag["zeile"] for eintrag in fehler}
    gueltig = daten[~daten.index.isin(fehlerhafte_zeilen)][SPALTEN]
    gueltig = gueltig.astype({spalte: int for spalte in GRENZEN})
    return gueltig, fehler


def pruefe_datei(pfad):
    """Liest und prüft eine Datei. Gibt alle Zeilen, gültige Zeilen und Fehler zurück."""
    try:
        daten = lies_lieferung(pfad)
    except (pd.errors.ParserError, pd.errors.ParserWarning,
            pd.errors.EmptyDataError, UnicodeDecodeError):
        leer = pd.DataFrame(columns=SPALTEN)
        return leer, leer, [melde_datei(
            "alle", DATEI_UNLESBAR, "Aufbau der Datei stimmt nicht, Lieferung abgelehnt")]
    gueltig, fehler = pruefe_daten(daten)
    return daten, gueltig, fehler


def zaehle_unbekannt(daten):
    """Zählt „unknown“ je Spalte. Das ist kein Fehler, nur eine Information."""
    return {spalte: int((daten[spalte] == "unknown").sum())
            for spalte in KATEGORIEN if spalte in daten.columns}
