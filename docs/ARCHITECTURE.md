# Architektur von PollenRadar

Jeder Reiter hat ein eigenes Python-Package. Wer etwa die Tagesansicht
erweitert, arbeitet in `src/pollenradar/views/today/`. Die Navigation in
`app.py` bleibt dabei unverändert.

## Wo gehört mein Code hin?

Alle Modulpfade in der Tabelle beziehen sich auf `src/pollenradar/`.

| Aufgabe | Modul |
| --- | --- |
| Seite konfigurieren, Reiter anlegen und Ansichten aufrufen | `app.py` |
| JSON abrufen | `data/api_client.py` |
| CSV-Dateien einlesen | `data/csv_loader.py` |
| Daten für die Analyse vorbereiten | `data/preprocessing.py` |
| Allgemeine Kennzahlen berechnen | `shared/statistics.py` |
| Wiederverwendbare Diagramme erstellen | `shared/charts.py` |
| Gemeinsame Bezeichnungen und Farben festlegen | `shared/constants.py` |

Der Python-Client enthält bislang die allgemeine Funktion `fetch_json()`.
Die Anmeldung und die ortsbezogenen Abfragen sind für Issue #25 vorgesehen.
Die [API-Dokumentation](API.md) beschreibt die verfügbaren Endpunkte.

## Ansichten

| Reiter | Einstiegspunkt | Zugehörige Tests |
| --- | --- | --- |
| Dashboard | `views/dashboard/view.py` | `tests/views/dashboard/` |
| Heute | `views/today/view.py` | `tests/views/today/` |
| Wochenübersicht | `views/weekly/view.py` | `tests/views/weekly/` |
| Regionalvergleich | `views/regional/view.py` | `tests/views/regional/` |

Jede Ansicht stellt eine Funktion `render()` bereit. In `app.py` sieht
der Aufruf für den Reiter **Heute** so aus:

```python
from pollenradar.views.today import view as today

# Innerhalb von main(), nachdem st.tabs() die Reiter erstellt hat
with tab_today:
    today.render()
```

Die Ansichten zeigen derzeit Platzhalter. Für neue Funktionen gilt folgende
Aufteilung am Beispiel einer Tagesstatistik.

1. In `today/analysis.py` die Stundenwerte aus einem DataFrame nach Datum
   filtern. Das Datum als Parameter übergeben, damit sich die Funktion mit
   festen Testdaten prüfen lässt.
2. In `today/charts.py` aus den gefilterten Daten ein Diagramm erzeugen.
3. In `today/view.py` die Ergebnisse mit Streamlit anzeigen und bei fehlenden
   Daten einen Hinweis ausgeben.

Wenn mehrere Ansichten dieselbe Berechnung benötigen, gehört sie in
`shared/statistics.py`. So muss die Wochenübersicht keine internen Funktionen
der Tagesansicht importieren. Datenzugriff und Berechnungen bleiben unabhängig
von Streamlit.

## Tests

Die Testordner spiegeln die Zuständigkeiten im Quellcode wider.
`tests/data/` prüft die Datenverarbeitung, `tests/shared/` die gemeinsamen
Funktionen und `tests/views/` die einzelnen Ansichten. Die drei Tests in
`tests/test_app.py` prüfen den App-Start sowie Anzahl, Namen und Reihenfolge
der Reiter.

Nach der [Installation](../README.md) lassen sich die Navigationstests im
Projektordner separat ausführen:

```bash
python -m pytest tests/test_app.py -v
```

Vor einem Pull Request die [Entwicklungsrichtlinien](../CONTRIBUTING.md)
beachten und alle Prüfungen ausführen:

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest
```
