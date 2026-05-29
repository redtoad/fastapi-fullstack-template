from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


class WeatherFetch(SQLModel, table=True):
    """Stores the most recent successful weather fetch for each city/country pair.

    The composite primary key (city, country) means each location has at most
    one row; subsequent fetches for the same city overwrite it in place.
    lat/lon record the coordinates of the request that produced the stored data.
    """

    __tablename__ = "weather_fetch"

    # city name as returned by OpenWeatherMap
    city: str = Field(primary_key=True)
    # ISO 3166-1 alpha-2 code, e.g. "DE"
    country: str = Field(primary_key=True)
    # weather description, title-cased
    condition: str
    # OWM icon code — https://openweathermap.org/weather-conditions#Icon-list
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
    # latitude of the request that produced this row
    lat: float
    # longitude of the request that produced this row
    lon: float
    # UTC timestamp of the last successful fetch
    fetched_at: datetime = Field(default_factory=_now_utc)
