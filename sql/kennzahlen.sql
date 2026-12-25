-- Kennzahlen für den Report.
--
-- HINWEIS: Der Datensatz enthält kein Jahr, nur Tag und Monat.
-- „Mai“ fasst deshalb alle Mai-Monate des Zeitraums zusammen.
-- Eine Entwicklung über die Zeit lässt sich daraus nicht ablesen.
--
-- Begriffe:
--   Datensatz      = eine Zeile, also eine kontaktierte Person in der Kampagne
--   Abschluss      = y = 'yes' (Termineinlage abgeschlossen)
--   Abschlussquote = Abschlüsse geteilt durch Datensätze
--   Kontakte       = campaign (Kontakte mit dieser Person in dieser Kampagne)
--
-- Jede Abfrage beginnt mit einer Zeile „-- name: ...“.
-- Unter diesem Namen liest das Python-Skript die Abfrage ein.

-- name: gesamt
SELECT
    COUNT(*)                         AS datensaetze,
    SUM(y = 'yes')                   AS abschluesse,
    1.0 * SUM(y = 'yes') / COUNT(*)  AS abschlussquote,
    SUM(campaign)                    AS kontakte
FROM kontakte;

-- name: monat
SELECT
    month                            AS gruppe,
    COUNT(*)                         AS datensaetze,
    SUM(y = 'yes')                   AS abschluesse,
    1.0 * SUM(y = 'yes') / COUNT(*)  AS abschlussquote,
    SUM(campaign)                    AS kontakte
FROM kontakte
GROUP BY month
ORDER BY CASE month
    WHEN 'jan' THEN 1  WHEN 'feb' THEN 2  WHEN 'mar' THEN 3
    WHEN 'apr' THEN 4  WHEN 'may' THEN 5  WHEN 'jun' THEN 6
    WHEN 'jul' THEN 7  WHEN 'aug' THEN 8  WHEN 'sep' THEN 9
    WHEN 'oct' THEN 10 WHEN 'nov' THEN 11 WHEN 'dec' THEN 12
END;

-- name: beruf
SELECT
    job                              AS gruppe,
    COUNT(*)                         AS datensaetze,
    SUM(y = 'yes')                   AS abschluesse,
    1.0 * SUM(y = 'yes') / COUNT(*)  AS abschlussquote,
    SUM(campaign)                    AS kontakte
FROM kontakte
GROUP BY job
ORDER BY abschlussquote DESC;

-- name: altersgruppe
SELECT
    CASE
        WHEN age < 30 THEN '18 bis 29'
        WHEN age < 40 THEN '30 bis 39'
        WHEN age < 50 THEN '40 bis 49'
        WHEN age < 60 THEN '50 bis 59'
        ELSE '60 und älter'
    END                              AS gruppe,
    COUNT(*)                         AS datensaetze,
    SUM(y = 'yes')                   AS abschluesse,
    1.0 * SUM(y = 'yes') / COUNT(*)  AS abschlussquote,
    SUM(campaign)                    AS kontakte
FROM kontakte
GROUP BY gruppe
ORDER BY gruppe;

-- name: anzahl_kontakte
SELECT
    CASE
        WHEN campaign = 1  THEN '1 Kontakt'
        WHEN campaign = 2  THEN '2 Kontakte'
        WHEN campaign = 3  THEN '3 Kontakte'
        WHEN campaign <= 5 THEN '4 bis 5 Kontakte'
        WHEN campaign <= 10 THEN '6 bis 10 Kontakte'
        ELSE 'Mehr als 10 Kontakte'
    END                              AS gruppe,
    COUNT(*)                         AS datensaetze,
    SUM(y = 'yes')                   AS abschluesse,
    1.0 * SUM(y = 'yes') / COUNT(*)  AS abschlussquote,
    SUM(campaign)                    AS kontakte
FROM kontakte
GROUP BY gruppe
ORDER BY MIN(campaign);
