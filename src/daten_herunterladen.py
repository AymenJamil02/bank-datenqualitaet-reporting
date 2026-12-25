"""Schritt 1: Datensatz „Bank Marketing“ von UCI herunterladen.

Die Datei bank-full.csv liegt in einem ZIP, das selbst in einem ZIP liegt.
"""

import io
import urllib.request
import zipfile

from einstellungen import QUELLE_ZIP, ROHDATEI


def finde_csv(zip_inhalt, gesucht="bank-full.csv"):
    """Sucht die CSV-Datei im ZIP und auch in ZIP-Dateien innerhalb des ZIPs."""
    with zipfile.ZipFile(io.BytesIO(zip_inhalt)) as archiv:
        for name in archiv.namelist():
            if name.split("/")[-1] == gesucht:
                return archiv.read(name)
            if name.endswith(".zip"):
                treffer = finde_csv(archiv.read(name), gesucht)
                if treffer is not None:
                    return treffer
    return None


def herunterladen():
    """Lädt die Rohdatei herunter, falls sie noch nicht vorhanden ist."""
    if ROHDATEI.exists():
        print("Rohdatei ist schon vorhanden, kein Download nötig.")
        return

    print("Lade Datensatz von UCI ...")
    with urllib.request.urlopen(QUELLE_ZIP, timeout=60) as antwort:
        inhalt = finde_csv(antwort.read())
    if inhalt is None:
        raise FileNotFoundError("bank-full.csv wurde im ZIP nicht gefunden.")

    ROHDATEI.parent.mkdir(parents=True, exist_ok=True)
    ROHDATEI.write_bytes(inhalt)
    print(f"Gespeichert: {ROHDATEI.name} ({len(inhalt):,} Bytes)")


if __name__ == "__main__":
    herunterladen()
