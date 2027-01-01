"""Client für externe Pollen-Datenquellen."""

import os
from typing import Any

import requests
from dotenv import load_dotenv


class PollenRadarAPIError(Exception):
    """Fehler bei der Kommunikation mit der PollenRadar-API."""


class PollenRadarClient:
    """Stellt einen zentralen Client für die PollenRadar REST-API bereit.

    Der Client ermöglicht den lesenden Zugriff auf regionale
    Pollenflugprognosen und stündliche Pollendaten.

    Die Konfiguration erfolgt über Umgebungsvariablen.
    HTTP-Anfragen werden über eine gemeinsame Session ausgeführt.

    Attributes:
        base_url: Basis-URL der PollenRadar-API.
        timeout: Zeitlimit für HTTP-Anfragen in Sekunden.
        session: HTTP-Session mit optionaler Basic Authentication.
    """

    def __init__(self) -> None:
        """Initialisiert den API-Client anhand der Umgebungsvariablen.

        Lädt die Konfiguration aus der .env-Datei und erstellt eine
        HTTP-Session. Falls kein Timeout konfiguriert wurde, wird ein
        Standardwert von 40 Sekunden verwendet.

        Sind Benutzername und Passwort vorhanden, wird die
        HTTP Basic Authentication aktiviert.

        Raises:
            KeyError: Wenn die Basis-URL nicht konfiguriert ist.
            ValueError: Wenn der Timeout keine gültige Zahl ist.
        """

        load_dotenv(interpolate=False)

        self.base_url = os.environ["POLLENRADAR_API_BASE_URL"].rstrip("/")
        self.timeout = float(os.getenv("POLLENRADAR_API_TIMEOUT", "40"))
        self.session = requests.Session()

        username = os.getenv("POLLENRADAR_API_USERNAME")
        password = os.getenv("POLLENRADAR_API_PASSWORD")

        if username and password:
            self.session.auth = (username, password)

    def _get(self, endpoint: str, params: dict | None = None) -> Any:
        """Führt eine HTTP-GET-Anfrage an die PollenRadar-API aus.

        Args:
            endpoint: Relativer Pfad des API-Endpunkts.
            params: Optionale Query-Parameter der HTTP-Anfrage.

        Returns:
            Die dekodierte JSON-Antwort des Servers.

        Raises:
            PollenRadarAPIError: Bei einer Zeitüberschreitung,
                einem Verbindungsfehler, einem fehlerhaften HTTP-Status
                oder einer ungültigen JSON-Antwort.
        """

        url = f"{self.base_url}{endpoint}"

        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.Timeout as e:
            raise PollenRadarAPIError("Zeitüberschreitung bei API-Anfrage") from e
        except requests.ConnectionError as e:
            raise PollenRadarAPIError("Verbindung mit API fehlgeschlagen") from e
        except requests.HTTPError as e:
            raise PollenRadarAPIError("Fehlerhafter HTTP Status") from e
        except requests.exceptions.JSONDecodeError as e:
            raise PollenRadarAPIError("Ungültige JSON-Antwort") from e

    def get_health(self) -> dict:
        """Ruft den aktuellen Gesundheitsstatus der API ab.

            Returns:
                Ein Dictionary mit Status, Dienstname, Version und Zeitstempel.

        Raises:
             PollenRadarAPIError: Bei einer Zeitüberschreitung,
                einem Verbindungsfehler, einem fehlerhaften HTTP-Status
                oder einer ungültigen JSON-Antwort.
        """

        return self._get("/api/health")

    def get_regions(self) -> dict:
        """Ruft die Regionen ab.

        Returns:
                Ein Dictionary mit der Anzahl und einer Liste der verfügbaren Bundesländer.

        Raises:
            PollenRadarAPIError: Bei einer Zeitüberschreitung,
                einem Verbindungsfehler, einem fehlerhaften HTTP-Status
                oder einer ungültigen JSON-Antwort.
        """

        return self._get("/api/pollen/regions")

    def get_forecast(self) -> dict:
        """Ruft Prognosen ab.

        Returns:
            Ein Dictionary mit regionalen Pollenflugprognosen des DWD und dem Aktualisierungszeitpunkt.

        Raises:
            PollenRadarAPIError: Bei einer Zeitüberschreitung,
                    einem Verbindungsfehler, einem fehlerhaften HTTP-Status
                    oder einer ungültigen JSON-Antwort.
        """

        return self._get("/api/pollen/forecast")

    def get_hourly(self, latitude: float, longitude: float) -> dict:
        """Ruft stündliche Pollendaten anhand Koordinaten ab.

        Args:
            latitude: Breitengrad zwischen -90 und 90.
            longitude: Längengrad zwischen -180 und 180.

        Returns:
            Stündliche Pollendaten und Koordinaten.

        Raises:
            PollenRadarAPIError: Bei einer Zeitüberschreitung,
                    einem Verbindungsfehler, einem fehlerhaften HTTP-Status
                    oder einer ungültigen JSON-Antwort.
            ValueError: Wenn Koordinatenwerte außerhalb des validen Bereichs liegen.
        """

        if not -90 <= latitude <= 90:
            raise ValueError("Der Breitengrad muss zwischen -90 und 90 liegen.")
        if not -180 <= longitude <= 180:
            raise ValueError("Der Längengrad muss zwischen -180 und 180 liegen.")

        return self._get(
            "/api/pollen/hourly", {"latitude": latitude, "longitude": longitude}
        )

    def get_by_place(self, place: str, state: str | None = None) -> dict:
        """Ruft stündliche Pollendaten für einen Ortsnamen ab.

        Args:
            place: Name der gesuchten Ortschaft.
            state: Optionales Bundesland zur Eingrenzung der Ortssuche.

        Returns:
            Ein Dictionary mit Ortsinformationen und stündlichen
            Pollenflugprognosen.

        Raises:
            PollenRadarAPIError: Bei einer Zeitüberschreitung,
                einem Verbindungsfehler, einem fehlerhaften HTTP-Status
                oder einer ungültigen JSON-Antwort.
            ValueError: Wenn der Ortsname leer ist oder ausschließlich
                aus Leerzeichen besteht.
        """

        place = place.strip()
        if not place:
            raise ValueError("Der Ortsname darf nicht leer sein")
        params = {"place": place}
        if state and state.strip():
            params["state"] = state.strip()

        return self._get("/api/pollen/by-place", params)
