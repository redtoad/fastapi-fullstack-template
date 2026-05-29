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

    city: str = Field(primary_key=True)     # city name as returned by OpenWeatherMap
    country: str = Field(primary_key=True)  # ISO 3166-1 alpha-2 code, e.g. "DE"
    condition: str                           # weather description, title-cased
    icon: str                                # OWM icon code for the current weather condition
    temp_c: float                            # current temperature in °C
    feels_like_c: float                      # perceived temperature in °C
    temp_min_c: float                        # daily minimum temperature in °C
    temp_max_c: float                        # daily maximum temperature in °C
    humidity: int                            # relative humidity 0–100 %
    wind_kph: float                          # wind speed in km/h
    sunrise: int                             # Unix timestamp (UTC)
    sunset: int                              # Unix timestamp (UTC)
    lat: float                               # latitude of the request that produced this row
    lon: float                               # longitude of the request that produced this row
    fetched_at: datetime = Field(default_factory=_now_utc)  # UTC timestamp of the last successful fetch
