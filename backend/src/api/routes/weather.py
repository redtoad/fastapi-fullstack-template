from datetime import datetime, timezone
from typing import Annotated

import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from api.dependencies import SessionDep
from core.config import settings
from models.weather import WeatherFetch

router = APIRouter()


class WeatherResponse(BaseModel):
    """Current weather conditions returned by the /weather endpoint.

    Temperature fields are in Celsius, wind speed in km/h, and sunrise/sunset
    are Unix timestamps (UTC).
    """

    city: str                # city name as returned by OpenWeatherMap
    country: str             # ISO 3166-1 alpha-2 code, e.g. "DE"
    condition: str           # weather description, title-cased, e.g. "Scattered Clouds"
    icon: str                # OWM icon code; render via openweathermap.org/img/wn/{icon}@2x.png
    temp_c: float            # current temperature in °C
    feels_like_c: float      # perceived temperature in °C
    temp_min_c: float        # daily minimum temperature in °C
    temp_max_c: float        # daily maximum temperature in °C
    humidity: int            # relative humidity 0–100 %
    wind_kph: float          # wind speed in km/h
    sunrise: int             # Unix timestamp (UTC)
    sunset: int              # Unix timestamp (UTC)


@router.get("/weather", response_model=WeatherResponse)
async def get_weather(
    lat: Annotated[float, Query(ge=-90, le=90)],
    lon: Annotated[float, Query(ge=-180, le=180)],
    session: SessionDep,
) -> WeatherResponse:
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
