from pydantic import SecretStr, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Global application settings (loaded from env variables)."""

    model_config = SettingsConfigDict(
        # Use top level .env file (one level above ./backend/)
        env_file="../.env",
        env_ignore_empty=True,
        extra="ignore",
    )

    API_V1_STR: str = "/api/v1"              # URL prefix for all API routes
    FRONTEND_URL: str = "http://localhost:3000"  # allowed CORS origin for the Svelte frontend

    POSTGRES_HOST: str                       # PostgreSQL hostname
    POSTGRES_PORT: int = 5432               # PostgreSQL port
    POSTGRES_USER: str                       # PostgreSQL username
    POSTGRES_PASSWORD: str = ""             # PostgreSQL password
    POSTGRES_DB: str = ""                   # PostgreSQL database name

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    OPENAI_API_KEY: SecretStr               # OpenAI API key — reserved for future use
    OPENAI_API_BASEURL: str = "https://api.openai.com/v1/models"  # override to point at a local proxy or WebUI
    OPENWEATHERMAP_API_KEY: SecretStr       # free tier at openweathermap.org/appid


settings = Settings()  # type: ignore
