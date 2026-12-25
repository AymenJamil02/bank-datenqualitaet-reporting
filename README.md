# Bankdaten prüfen und auswerten

Dieses Projekt liest Bankdaten aus CSV-Dateien ein, prüft sie mit festen Regeln, speichert gültige Zeilen in SQLite und erstellt einen Excel-Report.

## Zweck

In einer Bank kommen Daten oft als tägliche Lieferung an. Bevor daraus ein Report entsteht, muss klar sein, ob die Daten stimmen. Das Projekt zeigt diesen Weg an einem öffentlichen Datensatz: von der Lieferung über die Prüfung und die Datenbank bis zum fertigen Report.

## Ergebnis

| Messung | Wert |
|---|---|
| Geprüfte Zeilen in 10 Lieferungen | 45.211 |
| Gültig und geladen | 45.210 |
| In der Fehlerliste | 1 |
| Abschlussquote gesamt | 11,7 % (5.289 von 45.210) |
| Eingebaute Fehler gefunden | 94 von 100 |
| Fehlalarme bei korrekten Zeilen | 0 von 45.110 |

Die gemeldete Zeile steht in `lieferung_07.csv`, Zeile 2057: 275 Kontakte mit einer Person vor der Kampagne. Der zweithöchste Wert im Datensatz ist 58.

![Abschlussquote nach Monat](docs/bilder/abschlussquote_monat.png)

![Abschlussquote nach Beruf](docs/bilder/abschlussquote_beruf.png)

- Die höchste Quote hat der März mit 52,0 %, aber nur bei 477 Datensätzen. Der Mai hat mit 13.766 die meisten Datensätze und mit 6,7 % die niedrigste Quote.
- Studierende (28,7 %) und Menschen im Ruhestand (22,8 %) schließen am häufigsten ab, Arbeiterinnen und Arbeiter am seltensten (7,3 %).
- Ab 60 Jahren liegt die Quote bei 33,6 %, zwischen 40 und 49 Jahren bei 9,1 %.
- Bei einem Kontakt liegt die Quote bei 14,6 %, bei mehr als 10 Kontakten bei 3,9 %.

Diese Zahlen beschreiben Zusammenhänge, keine Ursachen.

Der fertige Report liegt in [output/report.xlsx](output/report.xlsx).

### Fehlertest

In eine Kopie der Daten wurden 100 Fehler eingebaut, 20 je Art (Seed 42). Die Prüfregeln standen vorher fest und wurden danach nicht geändert.

| Fehlerart | Eingebaut | Gefunden |
|---|---|---|
| Leerer Wert | 20 | 20 |
| Falscher Datentyp | 20 | 20 |
| Ungültige Kategorie | 20 | 20 |
| Unplausibler Wert | 20 | 14 |
| Widerspruch | 20 | 20 |

Die 6 nicht gefundenen Fehler sind eine Null zu viel bei der Gesprächsdauer (4) oder bei der Anzahl der Kontakte (2). Aus 108 Sekunden wurden zum Beispiel 1.080. Der Wert ist falsch, liegt aber noch im erlaubten Bereich.

Alle Positionen stehen in [output/fehlertest_positionen.csv](output/fehlertest_positionen.csv).

## Daten

- Datensatz: [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) von UCI, Datei `bank-full.csv`
- Inhalt: Telefonkampagnen einer portugiesischen Bank für eine Termineinlage
- Umfang: 45.211 Zeilen und 17 Spalten, beim Start wird das geprüft
- Quellenangabe: Moro, S., Rita, P., & Cortez, P. (2014). Bank Marketing [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306
- Lizenz: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Änderungen: Die Datei wurde in 10 Teile zerlegt. Für den Fehlertest wurden in einer Kopie 100 Werte verändert.

Die Rohdaten liegen nicht im Repository. Das Skript lädt sie beim ersten Start herunter.

**Der Datensatz enthält kein Jahr**, nur Tag und Monat. „Mai“ fasst deshalb alle Mai-Monate zusammen. Eine Entwicklung über die Jahre lässt sich nicht ablesen.

## Ablauf

| Schritt | Was passiert | Datei |
|---|---|---|
| 1 | Datensatz herunterladen | `src/daten_herunterladen.py` |
| 2 | Rohdaten der Reihe nach in 10 Lieferungen aufteilen | `src/aufteilen.py` |
| 3 | Jede Lieferung prüfen, gültige Zeilen und Fehlerliste in SQLite speichern | `src/pruefen.py`, `src/datenbank.py` |
| 4 | Fehlertest mit 100 eingebauten Fehlern | `src/fehlertest.py` |
| 5 | Kennzahlen mit SQL berechnen und Excel-Report schreiben | `sql/kennzahlen.sql`, `src/report.py` |
| 6 | Report wieder einlesen und mit der Datenbank vergleichen | `src/report_abgleich.py` |

`src/start.py` führt alle Schritte nacheinander aus. Pfade, erlaubte Werte und Grenzen stehen in `src/einstellungen.py`.

Beim zweiten Start überspringt das Programm alle Lieferungen, die schon geladen sind. Es erkennt sie an der Prüfsumme des Inhalts und am Dateinamen.

## Prüfregeln

| Fehlerart | Regel | Folge |
|---|---|---|
| Datei nicht lesbar | Der Aufbau der CSV-Datei stimmt nicht, zum Beispiel zu viele Felder in einer Zeile | Lieferung abgelehnt |
| Fehlende Spalte | Alle 17 Spalten müssen vorhanden sein | Lieferung abgelehnt |
| Leerer Wert | Kein Feld darf leer sein | Zeile in die Fehlerliste |
| Falscher Datentyp | Zahlenspalten enthalten nur ganze Zahlen mit höchstens 15 Ziffern | Zeile in die Fehlerliste |
| Doppelte Zeile | Keine Zeile darf in allen 17 Spalten gleich sein wie eine frühere Zeile der Lieferung | Zweite Zeile in die Fehlerliste |
| Ungültige Kategorie | Der Wert muss in der Liste der erlaubten Werte stehen | Zeile in die Fehlerliste |
| Unplausibler Wert | Alter 18 bis 100, Tag 1 bis 31 und passend zum Monat, Gespräch höchstens 7.200 Sekunden, Kontakte (`campaign` 1 bis 100, `previous` 0 bis 100), `pdays` -1 bis 3.650 | Zeile in die Fehlerliste |
| Widerspruch | Nie kontaktiert, aber frühere Kontakte oder ein früheres Ergebnis | Zeile in die Fehlerliste |
| Widerspruch | Früher kontaktiert, aber null frühere Kontakte | Zeile in die Fehlerliste |
| Widerspruch | Abschluss bei einer Gesprächsdauer von 0 Sekunden | Zeile in die Fehlerliste |

Kein Fehler sind ein negativer Kontostand und der Wert „unknown“. „unknown“ wird je Spalte gezählt und steht im Blatt Datenqualität.

Die Fehlerliste nennt Datei, Zeile, Spalte, Fehlerart, Grund und Wert. Sie steht im Report und in [output/fehlerliste.csv](output/fehlerliste.csv).

## Grenzen

- Die Grenzwerte sind eigene Annahmen nach einem Blick auf die Daten. In einer Bank müsste der Fachbereich sie festlegen.
- Falsche Werte im erlaubten Bereich fallen nicht auf. Das zeigt der Fehlertest.
- Ein „unknown“ beim früheren Ergebnis trotz früherem Kontakt wird bewusst nicht gemeldet. Im Original betrifft das 5 Zeilen. Dieser Fall kam in der Zufallsauswahl des Fehlertests nicht vor. 20 von 20 heißt also nicht, dass jeder Widerspruch gefunden wird.
- Doppelte Zeilen werden nur innerhalb einer Lieferung erkannt, denn es gibt keine Kundennummer.
- Zusätzliche Spalten in einer Lieferung werden ignoriert.
- Die 10 Lieferungen sind simuliert. Einen automatischen täglichen Start gibt es nicht.

## Start in 3 Befehlen (Windows)

Voraussetzung ist Python 3.12 oder neuer, getestet mit Python 3.14 und 3.15. Im Projektordner in PowerShell ausführen:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src\start.py
```

Danach liegt der Report in `output\report.xlsx`.

Tests ausführen:

```powershell
.venv\Scripts\python -m pytest
```

Die 8 Tests prüfen die Regeln und das doppelte Laden mit kleinen, erfundenen Testdaten.

## Weitere Dokumente

- [docs/prozess.md](docs/prozess.md): der Ablauf ohne Technikbegriffe
- [ENTSCHEIDUNGEN.md](ENTSCHEIDUNGEN.md): was entschieden wurde und warum
