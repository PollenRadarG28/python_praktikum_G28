# PollenRadar API

Die REST-API liefert regionale DWD-Prognosen und stündliche Pollendaten von Open-Meteo als JSON.

## Zugriff

Die öffentliche Basis-URL lautet `https://hosting.wayvee-labs.de/pollen`.
Der Zugriff erfordert HTTP Basic Auth mit dem Benutzer `uni`. Das Passwort wird separat bereitgestellt.
Bei fehlenden oder falschen Zugangsdaten antwortet der Proxy mit HTTP 401.

```cmd
curl -u uni "https://hosting.wayvee-labs.de/pollen/api/health"
```

Curl fragt das Passwort interaktiv ab. Zugangsdaten nicht im Quellcode speichern.
Im internen Netz ist die API unter `http://192.168.178.75:8080` erreichbar.
Die folgenden Pfade werden an die öffentliche Basis-URL angehängt.

## Endpunkte

| Methode | Pfad | Beschreibung |
|---|---|---|
| GET | /api/health | Status, Dienstname, Version und Zeitstempel |
| GET | /api/pollen/regions | Alle 16 Bundesländer mit ID und ISO-Code |
| GET | /api/pollen/forecast | DWD-Prognosen für die DWD-Regionen |
| GET | /api/pollen/hourly | Stündliche Pollendaten für Koordinaten |
| GET | /api/pollen/by-place | Stündliche Pollendaten für einen Ort in Deutschland |
| GET | /openapi/v1.json | OpenAPI-Spezifikation |

### Bundesländer und DWD

Die Regionsantwort enthält `regionCount` und `regions`. Ein Eintrag enthält beispielsweise `id`, `name`, `code` und `isActive`.
Die DWD-Prognose enthält ebenfalls `regionCount` und `regions`. DWD-Gebiete entsprechen teilweise mehreren Bundesländern. Eine direkte Zuordnung der Prognosen zu allen 16 Ländern ist derzeit nicht implementiert.

### Koordinaten

`latitude` und `longitude` sind erforderlich. Zulässige Bereiche sind -90 bis 90 und -180 bis 180.

```cmd
curl -u uni "https://hosting.wayvee-labs.de/pollen/api/pollen/hourly?latitude=52.52&longitude=13.405"
```

Die Antwort enthält `latitude`, `longitude` und `hourly` mit Zeitpunkten und den entsprechenden Pollenwerten. Die Werte stammen aus Modellprognosen von Open-Meteo.

### Ortsname

Der Parameter `place` enthält den Ortsnamen. Optional filtert `state` nach dem Bundeslandnamen aus der Open-Meteo-Ortssuche, beispielsweise `Land Berlin`.

```cmd
curl -u uni "https://hosting.wayvee-labs.de/pollen/api/pollen/by-place?place=Berlin&state=Land%20Berlin"
```

Die Antwort enthält `place` mit Name, Koordinaten und Bundesland sowie `forecast` mit den stündlichen Daten.
Bei mehreren passenden Orten liefert die API HTTP 409 mit einer Liste unter `places`. Den passenden Bundeslandnamen als `state` erneut übergeben.

## Fehler

| Status | Bedeutung |
|---|---|
| 400 | Fehlende oder ungültige Parameter |
| 401 | Authentifizierung am Proxy fehlgeschlagen |
| 404 | Endpunkt oder Ort nicht gefunden |
| 409 | Mehrere passende Orte |
| 502 | Externe Datenquelle liefert keine gültige Antwort oder ist nicht erreichbar |
| 504 | Zeitlimit einer externen Anfrage überschritten |

## C#-Beispiel

```csharp
using System.Net.Http.Headers;
using System.Text;

using var client = new HttpClient();
var password = Environment.GetEnvironmentVariable("POLLEN_API_PASSWORD")
    ?? throw new InvalidOperationException("Passwort fehlt");
client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue(
    "Basic", Convert.ToBase64String(Encoding.UTF8.GetBytes($"uni:{password}")));
var json = await client.GetStringAsync(
    "https://hosting.wayvee-labs.de/pollen/api/pollen/by-place?place=Berlin&state=Land%20Berlin");
Console.WriteLine(json);
```

## Python-Beispiel

```python
import os
import requests

response = requests.get(
    "https://hosting.wayvee-labs.de/pollen/api/pollen/by-place",
    params={"place": "Berlin", "state": "Land Berlin"},
    auth=("uni", os.environ["POLLEN_API_PASSWORD"]),
    timeout=40,
)
response.raise_for_status()
print(response.json())
```

## Datenquellen

Der DWD stellt regionale Pollenflugprognosen bereit. Open-Meteo liefert die Ortssuche und stündliche Pollenmodelldaten. PollenRadar führt keine eigenen Messungen durch. Verfügbarkeit und Aktualität hängen von den Quellen ab.
