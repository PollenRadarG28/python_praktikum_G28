from unittest.mock import Mock, patch

import pytest
import requests

from pollenradar.data.api_client import PollenRadarAPIError, PollenRadarClient


@pytest.fixture
def client(monkeypatch):
    """Erstellt einen API-Client mit isolierter Testkonfiguration."""

    monkeypatch.setenv("POLLENRADAR_API_BASE_URL", "https://example.org")
    monkeypatch.setenv("POLLENRADAR_API_TIMEOUT", "40")
    monkeypatch.delenv("POLLENRADAR_API_USERNAME", raising=False)
    monkeypatch.delenv("POLLENRADAR_API_PASSWORD", raising=False)

    with patch("pollenradar.data.api_client.load_dotenv"):
        api = PollenRadarClient()

    with api.session, patch.object(api.session, "get"):
        yield api


def test_get_health(client):
    """Prüft den erfolgreichen Abruf des API-Status."""

    response = Mock()
    response.json.return_value = {"status": "Healthy"}
    client.session.get.return_value = response

    result = client.get_health()

    assert result == {"status": "Healthy"}

    client.session.get.assert_called_once_with(
        "https://example.org/api/health",
        params=None,
        timeout=40,
    )


def test_get_regions(client):
    """ "Prüft den erfoglreichen Abruf der Regionen."""
    response = Mock()
    expected = {
        "regionCount": 2,
        "regions": [
            {"id": 1, "name": "Schleswig-Holstein"},
            {"id": 2, "name": "Hamburg"},
        ],
    }
    response.json.return_value = expected
    client.session.get.return_value = response
    result = client.get_regions()

    assert result == expected
    client.session.get.assert_called_once_with(
        "https://example.org/api/pollen/regions",
        params=None,
        timeout=40,
    )


@pytest.mark.parametrize(
    "latitude, longitude",
    [
        (91, 10),
        (-91, 10),
        (53, 181),
        (53, -181),
    ],
)
def test_invalid_coordinates(client, latitude, longitude):
    with pytest.raises(ValueError):
        client.get_hourly(latitude, longitude)

    client.session.get.assert_not_called()


def test_get_hourly(client):
    response = Mock()
    expected = {
        "latitude": 53.9,
        "longitude": 10.7,
        "hourly": {
            "time": ["2025-04-01T12:00"],
            "grass_pollen": [0.0],
            "birch_pollen": [2.7],
            "alder_pollen": [10.1],
        },
    }
    response.json.return_value = expected
    client.session.get.return_value = response
    result = client.get_hourly(53.86893, 10.68729)

    assert result == expected
    client.session.get.assert_called_once_with(
        "https://example.org/api/pollen/hourly",
        params={"latitude": 53.86893, "longitude": 10.68729},
        timeout=40,
    )


def test_get_by_place(client):
    response = Mock()
    expected = {
        "place": {
            "name": "Lübeck",
            "admin1": "Schleswig-Holstein",
        },
        "forecast": {
            "hourly": {
                "time": ["2025-04-01T12:00"],
                "birch_pollen": [2.7],
            }
        },
    }
    response.json.return_value = expected
    client.session.get.return_value = response
    result = client.get_by_place("Lübeck")
    assert result == expected
    client.session.get.assert_called_once_with(
        "https://example.org/api/pollen/by-place",
        params={"place": "Lübeck"},
        timeout=40,
    )


def test_get_by_place_with_state(client):
    response = Mock()
    expected = {
        "place": {
            "name": "Lübeck",
            "admin1": "Schleswig-Holstein",
        },
        "forecast": {
            "hourly": {
                "time": ["2025-04-01T12:00"],
                "birch_pollen": [2.7],
            }
        },
    }
    response.json.return_value = expected
    client.session.get.return_value = response
    result = client.get_by_place("Lübeck", state="Schleswig-Holstein")
    assert result == expected
    client.session.get.assert_called_once_with(
        "https://example.org/api/pollen/by-place",
        params={"place": "Lübeck", "state": "Schleswig-Holstein"},
        timeout=40,
    )


@pytest.mark.parametrize("place", ["", " "])
def test_invalid_place(client, place):
    with pytest.raises(ValueError):
        client.get_by_place(place)

    client.session.get.assert_not_called()


def test_get_by_place_strips_state(client):
    client.get_by_place("Lübeck", state="  Schleswig-Holstein  ")

    client.session.get.assert_called_once_with(
        "https://example.org/api/pollen/by-place",
        params={"place": "Lübeck", "state": "Schleswig-Holstein"},
        timeout=40,
    )


def test_timeout(client):
    client.session.get.side_effect = requests.Timeout()
    with pytest.raises(PollenRadarAPIError):
        client.get_health()


def test_connection_error(client):
    client.session.get.side_effect = requests.ConnectionError()
    with pytest.raises(PollenRadarAPIError):
        client.get_health()


@pytest.mark.parametrize("status_code", [400, 404, 500])
def test_http_error(client, status_code):
    response = Mock()
    response.status_code = status_code
    response.raise_for_status.side_effect = requests.HTTPError(response=response)
    client.session.get.return_value = response

    with pytest.raises(PollenRadarAPIError):
        client.get_health()


def test_json_error(client):
    response = Mock()
    response.json.side_effect = requests.exceptions.JSONDecodeError(
        "Invalid JSON", "<html>", 0
    )
    client.session.get.return_value = response

    with pytest.raises(PollenRadarAPIError):
        client.get_health()


def test_get_forecast(client):
    response = Mock()
    expected = {
        "source": "DWD",
        "updatedAt": "2026-12-30T12:00:00",
        "regions": [{"id": 1, "name": "Schleswig-Holstein", "pollen": {}}],
    }
    response.json.return_value = expected
    client.session.get.return_value = response
    result = client.get_forecast()

    assert result == expected

    client.session.get.assert_called_once_with(
        "https://example.org/api/pollen/forecast",
        params=None,
        timeout=40,
    )


def test_without_authentication(client):
    assert client.session.auth is None


def test_with_authentication(monkeypatch):
    monkeypatch.setenv("POLLENRADAR_API_BASE_URL", "https://example.org")
    monkeypatch.setenv("POLLENRADAR_API_USERNAME", "testuser")
    monkeypatch.setenv("POLLENRADAR_API_PASSWORD", "testpassword")

    with patch("pollenradar.data.api_client.load_dotenv"):
        client = PollenRadarClient()

    assert client.session.auth == ("testuser", "testpassword")
