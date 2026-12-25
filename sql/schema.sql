-- Tabellen der Datenbank. Die Spalten heißen wie in der Quelldatei.
-- "default" steht in Anführungszeichen, weil es in SQL ein festes Wort ist.

-- Eine Zeile je Lieferung. Die Prüfsumme verhindert doppeltes Laden.
CREATE TABLE IF NOT EXISTS lieferungen (
    id                INTEGER PRIMARY KEY,
    datei             TEXT    NOT NULL,
    pruefsumme        TEXT    NOT NULL UNIQUE,
    status            TEXT    NOT NULL CHECK (status IN ('geladen', 'abgelehnt')),
    geladen_am        TEXT    NOT NULL,
    zeilen_gesamt     INTEGER NOT NULL,
    zeilen_gueltig    INTEGER NOT NULL,
    zeilen_fehlerhaft INTEGER NOT NULL
);

-- Nur gültige Zeilen. „zeile“ ist die Zeilennummer in der CSV-Datei.
CREATE TABLE IF NOT EXISTS kontakte (
    lieferung_id INTEGER NOT NULL REFERENCES lieferungen (id),
    zeile        INTEGER NOT NULL,
    age          INTEGER NOT NULL,
    job          TEXT    NOT NULL,
    marital      TEXT    NOT NULL,
    education    TEXT    NOT NULL,
    "default"    TEXT    NOT NULL,
    balance      INTEGER NOT NULL,
    housing      TEXT    NOT NULL,
    loan         TEXT    NOT NULL,
    contact      TEXT    NOT NULL,
    day          INTEGER NOT NULL,
    month        TEXT    NOT NULL,
    duration     INTEGER NOT NULL,
    campaign     INTEGER NOT NULL,
    pdays        INTEGER NOT NULL,
    previous     INTEGER NOT NULL,
    poutcome     TEXT    NOT NULL,
    y            TEXT    NOT NULL,
    PRIMARY KEY (lieferung_id, zeile)
);

-- Fehlerliste. Eine Zeile kann mehrere Fehler haben.
-- „zeile“ ist leer, wenn das Problem die ganze Datei betrifft.
CREATE TABLE IF NOT EXISTS fehler (
    lieferung_id INTEGER NOT NULL REFERENCES lieferungen (id),
    zeile        INTEGER,
    spalte       TEXT    NOT NULL,
    fehlerart    TEXT    NOT NULL,
    grund        TEXT    NOT NULL,
    wert         TEXT    NOT NULL
);

-- Anzahl „unknown“ je Lieferung und Spalte (kein Fehler).
CREATE TABLE IF NOT EXISTS unbekannt (
    lieferung_id INTEGER NOT NULL REFERENCES lieferungen (id),
    spalte       TEXT    NOT NULL,
    anzahl       INTEGER NOT NULL,
    PRIMARY KEY (lieferung_id, spalte)
);
