# Entscheidungen

Hier steht, was im Projekt entschieden wurde und warum.

## Daten

| Entscheidung | Grund |
|---|---|
| Aufteilung in 10 Dateien in Originalreihenfolge, die ersten Dateien bekommen eine Zeile mehr | 45.211 lässt sich nicht glatt durch 10 teilen |
| Dateinamen `lieferung_01.csv` bis `lieferung_10.csv` ohne Datum | Der Datensatz enthält kein Jahr, ein Datum wäre erfunden |
| Zeilen werden als Text kopiert | Die Werte bleiben genau wie in der Quelle |

## Prüfregeln (festgelegt vor dem Fehlertest)

| Entscheidung | Grund |
|---|---|
| Die Grenzen wurden nach einem Blick auf die Verteilung der Originaldaten gesetzt | Ohne Fachabteilung gibt es keine offizielle Vorgabe. In einer Bank müsste der Fachbereich sie bestätigen |
| Alter 18 bis 100 | Kunden sind volljährig, der höchste Wert im Original ist 95 |
| Gesprächsdauer höchstens 7.200 Sekunden | Ein Werbeanruf über 2 Stunden ist unplausibel, der höchste Wert ist 4.918 |
| `campaign` und `previous` höchstens 100 | Mehr als 100 Kontakte mit einer Person sind unplausibel. Gleiche Grenze für beide Spalten |
| `pdays` höchstens 3.650 | 10 Jahre, der höchste Wert ist 871 |
| Kontostand ohne Grenze | Negative Werte sind erlaubt, eine Obergrenze lässt sich ohne Fachbereich nicht begründen |
| 29. Februar ist erlaubt | Ohne Jahr ist nicht erkennbar, ob es ein Schaltjahr war |
| `poutcome = unknown` trotz früherem Kontakt ist kein Fehler | „unknown“ soll nur gezählt werden. Im Original betrifft das 5 Zeilen |
| Doppelte Zeile = in allen 17 Spalten gleich, nur innerhalb einer Lieferung | Es gibt keine Kundennummer. Zwei Personen könnten zufällig gleiche Werte haben |
| Groß- und Kleinschreibung sowie Leerzeichen werden nicht automatisch korrigiert | Die Prüfung meldet Fehler, sie verändert keine Daten |

## Laden

| Entscheidung | Grund |
|---|---|
| Eine Lieferung wird an der SHA-256-Prüfsumme erkannt, zusätzlich am Dateinamen | Gleicher Inhalt unter neuem Namen wird erkannt, ebenso eine geänderte Datei mit altem Namen |
| Fehlt eine Spalte oder ist die Datei nicht lesbar, wird die ganze Lieferung abgelehnt | Bei falschem Aufbau ist keine Zeile verlässlich |
| Eine abgelehnte Lieferung darf unter gleichem Namen korrigiert neu kommen | Sonst könnte der Absender den Fehler nicht beheben |
| Eine Zeile mit mindestens einem Fehler wird gar nicht geladen | In der Datenbank stehen nur vollständig gültige Zeilen |
| Die Spalten heißen in SQLite wie in der Quelle | Jede Zahl lässt sich leicht bis zur Datei zurückverfolgen |

## Fehlertest (festgelegt vor der ersten Messung)

| Entscheidung | Grund |
|---|---|
| 5 Arten: leerer Wert, falscher Datentyp, ungültige Kategorie, unplausibler Wert, Widerspruch | Sie ändern genau eine Zelle. Dadurch bleiben die Zeilennummern gleich und der Vergleich mit dem Original ist eindeutig |
| Doppelte Zeilen und fehlende Spalten werden mit pytest geprüft, nicht im Fehlertest | Zusätzliche Zeilen würden die Positionen verschieben |
| Die Fehler ahmen Eingabefehler nach, zum Beispiel eine Null zu viel | Fehler, die genau zu den Regeln passen, würden immer gefunden. Der Test hätte dann keine Aussage |
| Ein Teil der Fehler kann deshalb unentdeckt bleiben (1 Kontakt wird zu 10, `poutcome` wird zu „unknown“) | Der Test soll auch zeigen, was die Regeln nicht können |
| „Gefunden“ zählt nur bei richtiger Zeile und richtiger Fehlerart | Eine zufällige andere Meldung soll nicht als Treffer gelten |
| Seed 42, 100 verschiedene Zeilen, keine schon im Original gemeldete Zeile | Der Test ist wiederholbar und die Treffer sind eindeutig |
| Die Regeln werden nach der Messung nicht geändert | Sonst würde der Test nur noch bestätigen, was vorher angepasst wurde |

## Kennzahlen und Report

| Entscheidung | Grund |
|---|---|
| „Anzahl der Kontakte“ steht zweimal im Report: als Summe je Gruppe und als eigene Tabelle mit Abschlussquote | Beide Lesarten sind sinnvoll |
| Altersgruppen in Zehnerschritten, unten 18 bis 29 und oben 60 und älter | Leicht verständlich, jede Gruppe hat über 1.700 Datensätze |
| Im Report stehen feste Werte statt Excel-Formeln | Gerechnet wird nur an einer Stelle, in SQL. Der Abgleich prüft, dass beides übereinstimmt |
| Diagramme für Monat und Beruf, ohne Werteachse | Hier sind die Unterschiede am besten zu sehen. Die Werte stehen direkt an den Balken |
| Der Abgleich rundet auf 10 Nachkommastellen | Die Excel-Datei speichert Kommazahlen mit 16 Stellen, Python rechnet mit 17 |
| `report.xlsx` und die Ergebnisse des Fehlertests liegen im Repository | Man sieht das Ergebnis, ohne das Programm zu starten |
| Die Datenbank liegt nicht im Repository | Sie enthält fast alle Rohdaten und entsteht beim ersten Start von selbst |

## Technik

| Entscheidung | Grund |
|---|---|
| Feste Versionen in `requirements.txt` | Das Ergebnis bleibt wiederholbar |
| Ein Startskript für alle Schritte | Ein Befehl genügt, jede Datei bleibt trotzdem für sich verständlich |
| `STATUS.md` und `privat/` stehen in `.gitignore` | Persönliche Notizen gehören nicht in ein öffentliches Repository |
