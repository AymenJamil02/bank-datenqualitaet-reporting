"""Schritt 6: Report wieder einlesen und mit der Datenbank vergleichen.

So fällt auf, wenn beim Schreiben der Excel-Datei etwas verloren geht.
"""

from openpyxl import load_workbook

from datenbank import lies_kennzahlen, verbinde
from report import BERUFE, MONATE, REPORT

BLAETTER = ["Übersicht", "Kennzahlen", "Datenqualität", "Fehlerliste"]


def lies_tabelle(blatt, titel):
    """Liest die Tabelle unter einer Überschrift bis zur nächsten leeren Zeile."""
    zeilen = list(blatt.iter_rows(values_only=True))
    start = [zeile[0] for zeile in zeilen].index(titel) + 2     # Titel und Kopf
    tabelle = []
    for zeile in zeilen[start:]:
        if zeile[0] is None:
            break
        tabelle.append(zeile)
    return tabelle


def runde(werte):
    """Excel speichert Kommazahlen mit 16 Stellen, Python rechnet mit 17.

    Deshalb werden sie vor dem Vergleich auf 10 Nachkommastellen gerundet.
    """
    return [round(wert, 10) if isinstance(wert, float) else wert for wert in werte]


def gleiche_ab():
    """Bricht mit einer Meldung ab, sobald eine Zahl nicht übereinstimmt."""
    mappe = load_workbook(REPORT)
    if mappe.sheetnames != BLAETTER:
        raise ValueError(f"Unerwartete Blätter: {mappe.sheetnames}")
    for blatt in mappe:
        if blatt.max_row < 5:
            raise ValueError(f"Blatt {blatt.title} ist leer")

    verbindung = verbinde()
    kennzahlen = lies_kennzahlen(verbindung)
    summen = verbindung.execute(
        "SELECT SUM(zeilen_gesamt), SUM(zeilen_gueltig), SUM(zeilen_fehlerhaft)"
        " FROM lieferungen").fetchone()
    anzahl_fehler = verbindung.execute("SELECT COUNT(*) FROM fehler").fetchone()[0]
    verbindung.close()

    # Blatt Kennzahlen: jede Zeile jeder Tabelle vergleichen
    verglichen = 0
    for name, titel in [
        ("monat", "Abschlussquote nach Monat"),
        ("beruf", "Abschlussquote nach Beruf"),
        ("altersgruppe", "Abschlussquote nach Altersgruppe"),
        ("anzahl_kontakte", "Abschlussquote nach Anzahl der Kontakte"),
    ]:
        deutsch = {"monat": MONATE, "beruf": BERUFE}.get(name, {})
        soll = [
            runde([deutsch.get(z.gruppe, z.gruppe), z.datensaetze, z.abschluesse,
                   z.abschlussquote, z.kontakte])
            for z in kennzahlen[name].itertuples()
        ]
        ist = [runde(zeile) for zeile in lies_tabelle(mappe["Kennzahlen"], titel)]
        if ist != soll:
            raise ValueError(f"Abweichung in der Tabelle „{titel}“")
        verglichen += len(soll) * 4         # vier Zahlen je Zeile

    # Blatt Übersicht: Summen vergleichen
    werte = dict(zeile[:2] for zeile in mappe["Übersicht"].iter_rows(
        min_row=5, max_row=12, values_only=True))
    gesamt = kennzahlen["gesamt"].iloc[0]
    soll = {
        "Zeilen geprüft": summen[0],
        "Zeilen gültig und geladen": summen[1],
        "Zeilen in der Fehlerliste": summen[2],
        "Abschlüsse (Termineinlage)": gesamt["abschluesse"],
        "Abschlussquote gesamt": gesamt["abschlussquote"],
        "Kontakte in der Kampagne": gesamt["kontakte"],
    }
    for name, wert in soll.items():
        if runde([werte[name]]) != runde([wert]):
            raise ValueError(f"Abweichung bei „{name}“: {werte[name]} statt {wert}")
        verglichen += 1

    # Blatt Fehlerliste: gleich viele Einträge wie in der Datenbank
    if mappe["Fehlerliste"].max_row - 4 != anzahl_fehler:
        raise ValueError("Fehlerliste ist unvollständig")

    print(f"   {verglichen} Zahlen verglichen, alle stimmen überein.")


if __name__ == "__main__":
    gleiche_ab()
