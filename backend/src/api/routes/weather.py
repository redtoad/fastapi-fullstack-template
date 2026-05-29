from datetime import datetime, timezone
from typing import Annotated

import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from sqlmodel import select

from api.dependencies import SessionDep
from core.config import settings
from models.weather import WeatherFetch

router = APIRouter()


class WeatherResponse(BaseModel):
    """Current weather conditions returned by the /weather endpoint.

    Temperature fields are in Celsius, wind speed in km/h, and sunrise/sunset
    are Unix timestamps (UTC).
    """

    # city name as returned by OpenWeatherMap
    city: str
    # ISO 3166-1 alpha-2 code, e.g. "DE"
    country: str
    # weather description, title-cased, e.g. "Scattered Clouds"
    condition: str
    # OWM icon code; render via https://openweathermap.org/img/wn/{icon}@2x.png
    # icon list: https://openweathermap.org/weather-conditions#Icon-list
    icon: str
    # current temperature in °C
    temp_c: float
    # perceived temperature in °C
    feels_like_c: float
    # daily minimum temperature in °C
    temp_min_c: float
    # daily maximum temperature in °C
    temp_max_c: float
    # relative humidity 0–100 %
    humidity: int
    # wind speed in km/h
    wind_kph: float
    # Unix timestamp (UTC)
    sunrise: int
    # Unix timestamp (UTC)
    sunset: int


class HistoryEntry(BaseModel):
    city: str
    country: str
    condition: str
    icon: str
    temp_c: float
    fetched_at: datetime


@router.get("/weather/history", response_model=list[HistoryEntry])
def get_weather_history(session: SessionDep) -> list[HistoryEntry]:
    rows = session.exec(select(WeatherFetch).order_by(WeatherFetch.fetched_at.desc())).all()
    return [HistoryEntry(**r.model_dump()) for r in rows]


@router.get("/weather", response_model=WeatherResponse)
async def get_weather(
    lat: Annotated[float, Query(ge=-90, le=90)],
    lon: Annotated[float, Query(ge=-180, le=180)],
    session: SessionDep,
) -> WeatherResponse:
    # OWM Current Weather API: https://openweathermap.org/current
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": settings.OPENWEATHERMAP_API_KEY.get_secret_value(),
        "units": "metric",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Weather service timed out")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Weather service unavailable")

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Weather service error")

    data = response.json()
    try:
        result = WeatherResponse(
            city=data["name"],
            country=data["sys"]["country"],
            condition=data["weather"][0]["description"].title(),
            icon=data["weather"][0]["icon"],
            temp_c=data["main"]["temp"],
            feels_like_c=data["main"]["feels_like"],
            temp_min_c=data["main"]["temp_min"],
            temp_max_c=data["main"]["temp_max"],
            humidity=data["main"]["humidity"],
            wind_kph=round(data["wind"]["speed"] * 3.6, 1),
            sunrise=data["sys"]["sunrise"],
            sunset=data["sys"]["sunset"],
        )
    except (KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="Unexpected response from weather service")

    fetch = session.get(WeatherFetch, (result.city, result.country))
    if fetch is None:
        fetch = WeatherFetch(lat=lat, lon=lon, **result.model_dump())
        session.add(fetch)
    else:
        for field, value in result.model_dump().items():
            setattr(fetch, field, value)
        fetch.lat = lat
        fetch.lon = lon
        fetch.fetched_at = datetime.now(timezone.utc)
    session.commit()

    return result
