# So entsteht der Report

Diese Seite erklärt den Ablauf ohne Technikbegriffe.

## Worum geht es?

Eine Bank hat Kundinnen und Kunden angerufen und ihnen eine Termineinlage angeboten. Zu jeder angerufenen Person gibt es eine Zeile: Alter, Beruf, Kontostand, Datum des Anrufs und ob sie abgeschlossen hat.

Aus diesen Zeilen entsteht ein Report. Vorher wird geprüft, ob die Angaben stimmen können.

## Der Ablauf

1. **Lieferung kommt an.** Die Daten treffen in 10 Dateien ein, so als käme jeden Tag eine neue.
2. **Eingangskontrolle.** Jede Zeile wird geprüft. Fehlt etwas? Steht Text, wo eine Zahl hingehört? Gibt es das Datum überhaupt?
3. **Aussortieren mit Begründung.** Auffällige Zeilen kommen auf eine Fehlerliste. Dort steht, in welcher Datei und Zeile das Problem liegt und was nicht stimmt. Es wird nichts still gelöscht.
4. **Ablage.** Nur gültige Zeilen kommen in die Datenbank. Kommt dieselbe Datei noch einmal, wird sie übersprungen. So zählt niemand doppelt.
5. **Auswertung.** Das Programm berechnet, wie viele Angerufene abgeschlossen haben, getrennt nach Monat, Beruf, Altersgruppe und Anzahl der Kontakte.
6. **Report und Gegenkontrolle.** Die Ergebnisse landen in einer Excel-Datei. Danach vergleicht das Programm die Excel-Datei noch einmal mit der Datenbank.

## Was steht in der Excel-Datei?

| Blatt | Antwort auf die Frage |
|---|---|
| Übersicht | Was sind die wichtigsten Zahlen? |
| Kennzahlen | Wer schließt wie oft ab? |
| Datenqualität | Wie gut waren die gelieferten Daten? |
| Fehlerliste | Welche Zeilen muss sich jemand ansehen? |

## Wer macht was bei einem Fehler?

Das Programm meldet Fehler, es korrigiert sie nicht. Ein Mensch schaut sich die Fehlerliste an und klärt mit dem Absender, was richtig ist. Fehlt in einer Datei eine ganze Spalte, wird die Datei abgelehnt und muss neu geliefert werden.

## Was der Report nicht kann

- Er zeigt kein Jahr, weil die Daten keines enthalten. Alle Mai-Monate stehen zum Beispiel zusammen.
- Er findet nicht jeden Fehler. Steht bei der Gesprächsdauer 1.080 statt 108 Sekunden, ist das falsch, aber möglich. In einem Test mit 100 absichtlich eingebauten Fehlern wurden 94 gefunden.
- Er zeigt, wer häufiger abschließt, aber nicht, warum.
