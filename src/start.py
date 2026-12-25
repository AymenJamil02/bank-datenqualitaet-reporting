"""Startet den ganzen Ablauf von der Rohdatei bis zum Excel-Report."""

from aufteilen import aufteilen
from daten_herunterladen import herunterladen
from datenbank import lade_lieferung, lies_fehlerliste, verbinde
from einstellungen import LIEFERUNGEN, OUTPUT
from fehlertest import fehlertest
from report import erstelle_report
from report_abgleich import gleiche_ab


def main():
    print("1. Daten herunterladen")
    herunterladen()

    print("2. Rohdaten aufteilen")
    aufteilen()

    print("3. Lieferungen prüfen und in SQLite laden")
    OUTPUT.mkdir(exist_ok=True)
    verbindung = verbinde()
    for pfad in sorted(LIEFERUNGEN.glob("*.csv")):
        print(f"   {pfad.name}: {lade_lieferung(verbindung, pfad)}")

    # utf-8-sig und Semikolon, damit Excel die Datei direkt richtig öffnet
    lies_fehlerliste(verbindung).to_csv(
        OUTPUT / "fehlerliste.csv", sep=";", index=False, encoding="utf-8-sig")
    verbindung.close()

    print("4. Fehlertest mit eingebauten Fehlern")
    fehlertest()

    print("5. Excel-Report erstellen")
    erstelle_report()

    print("6. Report mit der Datenbank abgleichen")
    gleiche_ab()


if __name__ == "__main__":
    main()
