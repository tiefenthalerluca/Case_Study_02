# Case Study II – Geräte- und Nutzerverwaltung

MCI Innsbruck – Algorithmen & Datenstrukturen, 3. Semester.

## Funktionen

- Nutzer anlegen, suchen und löschen.
- Geräte anlegen, bearbeiten und löschen.
- Reservierungen anlegen, anzeigen und löschen; Überschneidungen werden geprüft.
- Reservierungsbedarfe pro Gerät dauerhaft in einer FIFO-Warteschlange speichern und verarbeiten.
- Wartungspläne mit Termin, Intervall und Kosten speichern, nächste Termine ändern und Quartalskosten anzeigen.

## Installation und Start

Python 3 und Git werden benötigt. Das Repository klonen und im Terminal öffnen:

```bash
git clone https://github.com/tiefenthalerluca/Case_Study_02.git
cd Case_Study_02
python -m venv .venv
```

Virtuelle Umgebung aktivieren (Windows PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Unter macOS gegebenenfalls python3 statt python verwenden.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Die Anwendung öffnet sich im Browser. Zuerst einen Nutzer und anschließend ein Gerät mit einem zukünftigen Lebensende anlegen.

## Aufbau

- UI: app.py und ui_*.py (Streamlit, Navigation über session_state).
- Business Logic: User, Device, Reservation und MaintenancePlan erben von Serializable. ReservationService und MaintenanceService enthalten die Fachlogik. ReservationQueue verwaltet die Reihenfolge der Bedarfe.
- Datenhaltung: DatabaseConnector als Singleton mit TinyDB. Die Datei database.json wird lokal angelegt.

Die Warteschlange verarbeitet den ältesten Bedarf zuerst. Bei einem Konflikt bleibt der Bedarf gespeichert. Ein geänderter Wartungstermin wird als neuer Bezugspunkt für das Wartungsintervall verwendet.

## Tests

```bash
python -m unittest discover -v
```

Vor der Abgabe zusätzlich im Browser prüfen: Nutzer und Gerät anlegen, überlappende Reservierung ablehnen, Bedarf einreihen und nach Freigabe verarbeiten, Anwendung neu starten und gespeicherte Daten prüfen, Wartungsplan anlegen und Quartalskosten kontrollieren.

## Abgabe

GitHub-Repository auf Sakai verlinken. Der main-Branch enthält die Implementierung der Case Study II.
