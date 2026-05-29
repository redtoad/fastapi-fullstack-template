def test_settings_has_openweathermap_key():
    from core.config import settings
    assert settings.OPENWEATHERMAP_API_KEY is not None
