"""Schritt 5: Excel-Report mit vier Blättern und zwei Diagrammen erstellen.

Alle Zahlen kommen aus SQLite oder aus dem Ergebnis des Fehlertests.
Hier wird nur formatiert, nicht neu gerechnet.
"""

import json
from datetime import date

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from datenbank import lies_fehlerliste, lies_kennzahlen, verbinde
from einstellungen import FEHLERARTEN, OUTPUT, QUELLE_SEITE

REPORT = OUTPUT / "report.xlsx"

# --- Deutsche Beschriftungen -------------------------------------------
MONATE = {
    "jan": "Januar", "feb": "Februar", "mar": "März", "apr": "April",
    "may": "Mai", "jun": "Juni", "jul": "Juli", "aug": "August",
    "sep": "September", "oct": "Oktober", "nov": "November", "dec": "Dezember",
}
BERUFE = {
    "admin.": "Verwaltung", "blue-collar": "Arbeiter/in",
    "entrepreneur": "Unternehmer/in", "housemaid": "Haushaltshilfe",
    "management": "Management", "retired": "Im Ruhestand",
    "self-employed": "Selbstständig", "services": "Dienstleistung",
    "student": "Studierende", "technician": "Techniker/in",
    "unemployed": "Arbeitslos", "unknown": "Unbekannt",
}

# --- Aussehen ----------------------------------------------------------
BLAU = "257DE0"
SCHRIFT = "Arial"
TITEL = Font(name=SCHRIFT, size=16, bold=True, color="1F3864")
ABSCHNITT = Font(name=SCHRIFT, size=12, bold=True, color="1F3864")
NORMAL = Font(name=SCHRIFT, size=10)
GRAU = Font(name=SCHRIFT, size=10, italic=True, color="595959")
KOPF = Font(name=SCHRIFT, size=10, bold=True, color="FFFFFF")
KOPF_FUELLUNG = PatternFill("solid", fgColor="1F3864")
LINIE = Border(bottom=Side(style="thin", color="D9D9D9"))
GANZZAHL = "#,##0"
PROZENT = "0.0 %"


def schreibe_text(blatt, zelle, text, schrift=NORMAL):
    blatt[zelle] = text
    blatt[zelle].font = schrift


def schreibe_tabelle(blatt, startzeile, kopf, zeilen, formate):
    """Schreibt Kopfzeile und Daten. Gibt die Nummer der letzten Zeile zurück."""
    for spalte, text in enumerate(kopf, start=1):
        zelle = blatt.cell(startzeile, spalte, text)
        zelle.font, zelle.fill = KOPF, KOPF_FUELLUNG
        # Überschriften von Zahlenspalten stehen rechts wie die Zahlen
        seite = "right" if formate[spalte - 1] else "left"
        zelle.alignment = Alignment(horizontal=seite, indent=1)

    nummer = startzeile
    for nummer, werte in enumerate(zeilen, start=startzeile + 1):
        for spalte, wert in enumerate(werte, start=1):
            zelle = blatt.cell(nummer, spalte, wert)
            zelle.font, zelle.border = NORMAL, LINIE
            if isinstance(wert, str):
                zelle.data_type = "s"   # Text mit „=“ am Anfang ist keine Formel
            seite = "right" if formate[spalte - 1] else "left"
            zelle.alignment = Alignment(horizontal=seite, indent=1)
            if formate[spalte - 1]:
                zelle.number_format = formate[spalte - 1]
    return nummer


def setze_breiten(blatt, breiten):
    for spalte, breite in enumerate(breiten, start=1):
        blatt.column_dimensions[get_column_letter(spalte)].width = breite


def balkendiagramm(blatt, titel, erste_zeile, letzte_zeile, waagerecht=False):
    """Diagramm der Abschlussquote (Spalte D) je Gruppe (Spalte A)."""
    diagramm = BarChart()
    diagramm.type = "bar" if waagerecht else "col"
    diagramm.title = titel
    diagramm.title.overlay = False
    diagramm.add_data(Reference(blatt, min_col=4, min_row=erste_zeile, max_row=letzte_zeile))
    diagramm.set_categories(
        Reference(blatt, min_col=1, min_row=erste_zeile, max_row=letzte_zeile))
    diagramm.legend = None              # nur eine Datenreihe, Titel genügt
    diagramm.roundedCorners = False
    diagramm.gapWidth = 60

    # Die Werte stehen an den Balken. Werteachse und Gitterlinien entfallen deshalb.
    reihe = diagramm.series[0]
    reihe.graphicalProperties = GraphicalProperties(solidFill=BLAU)
    reihe.dLbls = DataLabelList()
    reihe.dLbls.showVal = True
    reihe.dLbls.showSerName = reihe.dLbls.showCatName = reihe.dLbls.showLegendKey = False
    reihe.dLbls.numFmt = PROZENT
    diagramm.y_axis.majorGridlines = None
    diagramm.y_axis.scaling.min = 0
    diagramm.y_axis.delete = True
    diagramm.x_axis.delete = False
    if waagerecht:
        diagramm.x_axis.scaling.orientation = "maxMin"   # höchster Wert oben
    diagramm.width, diagramm.height = 14, 9
    return diagramm


# --- Die vier Blätter --------------------------------------------------

def blatt_uebersicht(blatt, lieferungen, gesamt, fehlertest):
    schreibe_text(blatt, "A1", "Report Bankdaten: Prüfung und Kennzahlen", TITEL)
    schreibe_text(blatt, "A2", f"Erstellt am {date.today():%d.%m.%Y}", GRAU)

    gefunden = sum(art["gefunden"] for art in fehlertest["je_fehlerart"])
    eingebaut = sum(art["eingebaut"] for art in fehlertest["je_fehlerart"])
    zeilen = [
        ("Lieferungen geladen", int((lieferungen["status"] == "geladen").sum()), GANZZAHL),
        ("Zeilen geprüft", int(lieferungen["zeilen_gesamt"].sum()), GANZZAHL),
        ("Zeilen gültig und geladen", int(lieferungen["zeilen_gueltig"].sum()), GANZZAHL),
        ("Zeilen in der Fehlerliste", int(lieferungen["zeilen_fehlerhaft"].sum()), GANZZAHL),
        ("Abschlüsse (Termineinlage)", int(gesamt["abschluesse"]), GANZZAHL),
        ("Abschlussquote gesamt", float(gesamt["abschlussquote"]), PROZENT),
        ("Kontakte in der Kampagne", int(gesamt["kontakte"]), GANZZAHL),
        ("Fehlertest: gefundene Fehler", f"{gefunden} von {eingebaut}", "@"),
    ]
    schreibe_tabelle(
        blatt, 4, ["Kennzahl", "Wert"], [zeile[:2] for zeile in zeilen], [None, GANZZAHL])
    for nummer, (_, _, zahlenformat) in enumerate(zeilen, start=5):
        blatt.cell(nummer, 2).number_format = zahlenformat

    hinweise = [
        "Der Datensatz enthält kein Jahr. Monate fassen alle Jahre zusammen.",
        "Abschlussquote = Abschlüsse geteilt durch gültige Datensätze.",
        "„unknown“ zählt als eigener Wert, nicht als Fehler.",
        f"Quelle: UCI Bank Marketing, Lizenz CC BY 4.0, {QUELLE_SEITE}",
    ]
    # Rechts neben der Tabelle stehen die Diagramme, darunter die Hinweise.
    schreibe_text(blatt, "A23", "Hinweise", ABSCHNITT)
    for nummer, hinweis in enumerate(hinweise, start=24):
        schreibe_text(blatt, f"A{nummer}", hinweis)
    setze_breiten(blatt, [34, 14, 3])


def blatt_kennzahlen(blatt, kennzahlen):
    """Schreibt vier Tabellen untereinander. Merkt sich die Zeilen für die Diagramme."""
    schreibe_text(blatt, "A1", "Kennzahlen", TITEL)
    schreibe_text(blatt, "A2", "Der Datensatz enthält kein Jahr. "
                  "Gleiche Monate aus verschiedenen Jahren sind zusammengefasst.", GRAU)
    tabellen = [
        ("monat", "Abschlussquote nach Monat", "Monat", MONATE),
        ("beruf", "Abschlussquote nach Beruf", "Beruf", BERUFE),
        ("altersgruppe", "Abschlussquote nach Altersgruppe", "Altersgruppe", {}),
        ("anzahl_kontakte", "Abschlussquote nach Anzahl der Kontakte",
         "Kontakte je Person", {}),
    ]
    bereiche = {}
    start = 4
    for name, titel, erste_spalte, deutsch in tabellen:
        schreibe_text(blatt, f"A{start}", titel, ABSCHNITT)
        zeilen = [
            (deutsch.get(z.gruppe, z.gruppe), z.datensaetze, z.abschluesse,
             z.abschlussquote, z.kontakte)
            for z in kennzahlen[name].itertuples()
        ]
        letzte = schreibe_tabelle(
            blatt, start + 1,
            [erste_spalte, "Datensätze", "Abschlüsse", "Abschlussquote", "Kontakte gesamt"],
            zeilen, [None, GANZZAHL, GANZZAHL, PROZENT, GANZZAHL])
        bereiche[name] = (start + 2, letzte)
        start = letzte + 3
    setze_breiten(blatt, [26, 14, 14, 16, 18])
    return bereiche


def blatt_datenqualitaet(blatt, lieferungen, fehlerliste, unbekannt, fehlertest):
    schreibe_text(blatt, "A1", "Datenqualität", TITEL)

    schreibe_text(blatt, "A3", "Ergebnis je Lieferung", ABSCHNITT)
    letzte = schreibe_tabelle(
        blatt, 4, ["Datei", "Zeilen", "Gültig", "Fehlerhaft", "Status"],
        lieferungen[["datei", "zeilen_gesamt", "zeilen_gueltig",
                     "zeilen_fehlerhaft", "status"]].values.tolist(),
        [None, GANZZAHL, GANZZAHL, GANZZAHL, None])

    start = letzte + 3
    schreibe_text(blatt, f"A{start}", "Meldungen je Fehlerart", ABSCHNITT)
    anzahl = fehlerliste["fehlerart"].value_counts()
    letzte = schreibe_tabelle(
        blatt, start + 1, ["Fehlerart", "Meldungen"],
        [(art, int(anzahl.get(art, 0))) for art in FEHLERARTEN], [None, GANZZAHL])

    start = letzte + 3
    schreibe_text(blatt, f"A{start}", "Wert „unknown“ je Spalte (kein Fehler)", ABSCHNITT)
    gesamt = int(lieferungen["zeilen_gesamt"].sum())
    letzte = schreibe_tabelle(
        blatt, start + 1, ["Spalte", "Anzahl", "Anteil"],
        [(z.spalte, z.anzahl, z.anzahl / gesamt) for z in unbekannt.itertuples()],
        [None, GANZZAHL, PROZENT])

    start = letzte + 3
    schreibe_text(blatt, f"A{start}", "Fehlertest mit 100 eingebauten Fehlern", ABSCHNITT)
    letzte = schreibe_tabelle(
        blatt, start + 1, ["Fehlerart", "Eingebaut", "Gefunden", "Quote"],
        [(art["fehlerart"], art["eingebaut"], art["gefunden"],
          art["gefunden"] / art["eingebaut"]) for art in fehlertest["je_fehlerart"]],
        [None, GANZZAHL, GANZZAHL, "0 %"])
    korrekt = f"{fehlertest['korrekte_zeilen']:,}".replace(",", ".")
    schreibe_text(blatt, f"A{letzte + 1}",
                  f"Fehlalarme: {fehlertest['fehlalarme']} von {korrekt} korrekten Zeilen", GRAU)
    schreibe_text(blatt, f"A{letzte + 2}",
                  "Alle Positionen: output/fehlertest_positionen.csv", GRAU)
    setze_breiten(blatt, [26, 14, 14, 14, 14])


def blatt_fehlerliste(blatt, fehlerliste):
    schreibe_text(blatt, "A1", "Fehlerliste", TITEL)
    schreibe_text(blatt, "A2", "Diese Zeilen wurden nicht geladen. "
                  "Zeile = Zeilennummer in der CSV-Datei (Kopfzeile ist Zeile 1).", GRAU)
    zeilen = [
        (z.datei, "ganze Datei" if pd.isna(z.zeile) else int(z.zeile),
         z.spalte, z.fehlerart, z.grund, z.wert)
        for z in fehlerliste.itertuples()
    ]
    letzte = schreibe_tabelle(
        blatt, 4, ["Datei", "Zeile", "Spalte", "Fehlerart", "Grund", "Wert"],
        zeilen, [None, "0", None, None, None, None])
    blatt.auto_filter.ref = f"A4:F{letzte}"
    blatt.freeze_panes = "A5"
    setze_breiten(blatt, [22, 12, 20, 24, 52, 32])


def erstelle_report():
    verbindung = verbinde()
    lieferungen = pd.read_sql_query("SELECT * FROM lieferungen ORDER BY datei", verbindung)
    unbekannt = pd.read_sql_query(
        "SELECT spalte, SUM(anzahl) AS anzahl FROM unbekannt "
        "GROUP BY spalte HAVING SUM(anzahl) > 0 ORDER BY anzahl DESC", verbindung)
    kennzahlen = lies_kennzahlen(verbindung)
    fehlerliste = lies_fehlerliste(verbindung)
    verbindung.close()
    fehlertest = json.loads(
        (OUTPUT / "fehlertest_ergebnis.json").read_text(encoding="utf-8"))

    mappe = Workbook()
    uebersicht = mappe.active
    uebersicht.title = "Übersicht"
    kennzahlen_blatt = mappe.create_sheet("Kennzahlen")
    qualitaet_blatt = mappe.create_sheet("Datenqualität")
    fehler_blatt = mappe.create_sheet("Fehlerliste")

    blatt_uebersicht(uebersicht, lieferungen, kennzahlen["gesamt"].iloc[0], fehlertest)
    bereiche = blatt_kennzahlen(kennzahlen_blatt, kennzahlen)
    blatt_datenqualitaet(qualitaet_blatt, lieferungen, fehlerliste, unbekannt, fehlertest)
    blatt_fehlerliste(fehler_blatt, fehlerliste)

    # Beide Diagramme stehen auf der Übersicht, die Daten im Blatt Kennzahlen.
    uebersicht.add_chart(balkendiagramm(
        kennzahlen_blatt, "Abschlussquote nach Monat (ohne Jahr)",
        *bereiche["monat"]), "D4")
    uebersicht.add_chart(balkendiagramm(
        kennzahlen_blatt, "Abschlussquote nach Beruf",
        *bereiche["beruf"], waagerecht=True), "L4")

    for blatt in mappe:
        blatt.sheet_view.showGridLines = False
        # Beim Drucken auf Seitenbreite anpassen, die langen Tabellen im Hochformat
        blatt.sheet_properties.pageSetUpPr.fitToPage = True
        blatt.page_setup.paperSize = blatt.PAPERSIZE_A4
        if blatt in (kennzahlen_blatt, qualitaet_blatt):
            blatt.page_setup.orientation = "portrait"
        else:
            blatt.page_setup.orientation = "landscape"
            blatt.page_setup.fitToHeight = 0
    try:
        mappe.save(REPORT)
    except PermissionError:
        raise SystemExit("report.xlsx ist noch in Excel geöffnet. "
                         "Bitte schließen und neu starten.")
    print(f"   Gespeichert: {REPORT.name}")


if __name__ == "__main__":
    erstelle_report()
