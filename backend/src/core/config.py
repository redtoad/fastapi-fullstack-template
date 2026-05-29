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

    # URL prefix for all API routes
    API_V1_STR: str = "/api/v1"
    # allowed CORS origin for the Svelte frontend
    FRONTEND_URL: str = "http://localhost:3000"

    # PostgreSQL connection
    POSTGRES_HOST: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""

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

    # OpenAI API key — reserved for future use
    OPENAI_API_KEY: SecretStr
    # override to point at a local proxy or WebUI
    OPENAI_API_BASEURL: str = "https://api.openai.com/v1/models"
    # free tier API key — register at https://openweathermap.org/appid
    OPENWEATHERMAP_API_KEY: SecretStr


settings = Settings()  # type: ignore
