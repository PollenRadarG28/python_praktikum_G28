# PollenRadar Analytics

Python-Projekt im Rahmen des Informatik-Praktikums an der TH Lübeck.

Ziel ist es, Pollendaten über eine REST-API abzurufen, statistisch auszuwerten und mit Streamlit grafisch darzustellen.

## Voraussetzungen

- Python 3.13
- Git
- VS Code oder eine andere Python-IDE

## 1. Repository klonen

Öffne ein Terminal und führe folgende Befehle aus:

```bash
git clone https://github.com/PollenRadarG28/python_praktikum_G28.git
cd python_praktikum_G28
```

## 2. Virtuelle Umgebung erstellen

Jeder Entwickler erstellt eine eigene virtuelle Python-Umgebung.

**Windows (PowerShell):**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

Nach der Aktivierung sollte `(.venv)` im Terminal angezeigt werden.

## 3. Abhängigkeiten installieren

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

Alle benötigten Python-Bibliotheken werden dadurch installiert.

## 4. API konfigurieren

Für den Zugriff auf die PollenRadar-API werden die
Verbindungseinstellungen über Umgebungsvariablen konfiguriert.

Kopiere zunächst die Datei `.env.example` im Projektverzeichnis.

### Windows (PowerShell)

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

Trage anschließend die entsprechenden Zugangsdaten
in der lokalen `.env`-Datei ein.

| Variable | Beschreibung |
|---|---|
| POLLENRADAR_API_BASE_URL | Basis-URL der API |
| POLLENRADAR_API_USERNAME | Benutzername für Basic Authentication |
| POLLENRADAR_API_PASSWORD | Passwort für Basic Authentication |
| POLLENRADAR_API_TIMEOUT | Zeitlimit in Sekunden (Standard: 40) |

Die Zugangsdaten für den externen Zugriff werden innerhalb
der Projektgruppe separat bereitgestellt.

**Wichtig:** Die `.env`-Datei enthält vertrauliche Zugangsdaten
und darf nicht in das Git-Repository aufgenommen werden.

## 5. Anwendung starten

Im Projektordner ausführen:

```bash
streamlit run src/pollenradar/app.py
```

Die Anwendung ist anschließend normalerweise unter `http://localhost:8501` erreichbar.

## 6. Git-Workflow

Für jede Aufgabe wird ein eigener Branch erstellt.

```bash
git switch main
git pull
git switch -c feature/ISSUE-NUMMER-beschreibung
```

Nach der Bearbeitung:

```bash
git add .
git commit -m "feat: kurze Beschreibung"
git push -u origin feature/ISSUE-NUMMER-beschreibung
```

Anschließend auf GitHub einen Pull Request gegen `main` erstellen und das zugehörige Issue verknüpfen.

**Wichtig:** Nicht direkt auf `main` entwickeln.

## Projektstruktur

Die [Architekturdokumentation](docs/ARCHITECTURE.md) erklärt, wie ihr die vier
Reiter erweitert und wo die zugehörigen Tests liegen.

- `src/pollenradar/app.py` konfiguriert Streamlit und die Navigation.
- `src/pollenradar/views/` enthält je ein Package für Dashboard, Heute,
  Wochenübersicht und Regionalvergleich.
- `src/pollenradar/data/` bündelt Datenzugriff und Aufbereitung.
- `src/pollenradar/shared/` enthält gemeinsame Berechnungen und Diagramme.
- `tests/` enthält die automatisierten Tests.

## Hinweise

- `.venv/` wird nicht in Git hochgeladen.
- Neue Bibliotheken müssen in `requirements.txt` eingetragen werden.
- Änderungen werden über Pull Requests zusammengeführt.
- Aufgaben und Fortschritt werden über GitHub Issues und Projects verwaltet.
- Bei Problemen oder Fragen ein GitHub Issue beziehungsweise einen Kommentar erstellen.

## Projektteam

PollenRadarG28 – TH Lübeck
