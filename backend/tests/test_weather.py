import httpx
import pytest
import respx
from fastapi.testclient import TestClient

OWM_URL = "https://api.openweathermap.org/data/2.5/weather"

OWM_RESPONSE = {
    "name": "Berlin",
    "sys": {"country": "DE", "sunrise": 1716864240, "sunset": 1716921660},
    "weather": [{"description": "scattered clouds", "icon": "03d"}],
    "main": {
        "temp": 14.2,
        "feels_like": 13.1,
        "temp_min": 11.0,
        "temp_max": 16.5,
        "humidity": 72,
    },
    "wind": {"speed": 5.0},
}


@respx.mock
def test_weather_returns_200(client: TestClient):
    respx.get(OWM_URL).mock(return_value=httpx.Response(200, json=OWM_RESPONSE))

    response = client.get("/api/v1/weather?lat=52.52&lon=13.41")

    assert response.status_code == 200
    data = response.json()
    assert data["city"] == "Berlin"
    assert data["country"] == "DE"
    assert data["condition"] == "Scattered Clouds"
    assert data["icon"] == "03d"
    assert data["temp_c"] == 14.2
    assert data["feels_like_c"] == 13.1
    assert data["temp_min_c"] == 11.0
    assert data["temp_max_c"] == 16.5
    assert data["humidity"] == 72
    assert abs(data["wind_kph"] - 18.0) < 0.1  # 5.0 m/s * 3.6
    assert data["sunrise"] == 1716864240
    assert data["sunset"] == 1716921660


def test_weather_missing_params(client: TestClient):
    response = client.get("/api/v1/weather")
    assert response.status_code == 422


@respx.mock
def test_weather_owm_error(client: TestClient):
    respx.get(OWM_URL).mock(return_value=httpx.Response(401))

    response = client.get("/api/v1/weather?lat=52.52&lon=13.41")

    assert response.status_code == 502


@respx.mock
def test_weather_owm_timeout(client: TestClient):
    respx.get(OWM_URL).mock(side_effect=httpx.TimeoutException("timeout"))

    response = client.get("/api/v1/weather?lat=52.52&lon=13.41")

    assert response.status_code == 504


@respx.mock
def test_weather_network_error(client: TestClient):
    respx.get(OWM_URL).mock(side_effect=httpx.ConnectError("connection refused"))

    response = client.get("/api/v1/weather?lat=52.52&lon=13.41")

    assert response.status_code == 502
