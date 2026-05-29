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

    city: str = Field(primary_key=True)
    country: str = Field(primary_key=True)
    condition: str
    icon: str
    temp_c: float
    feels_like_c: float
    temp_min_c: float
    temp_max_c: float
    humidity: int
    wind_kph: float
    sunrise: int
    sunset: int
    lat: float
    lon: float
    fetched_at: datetime = Field(default_factory=_now_utc)
