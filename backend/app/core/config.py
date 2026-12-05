"""Централізована конфігурація: провайдер, параметри, секрети — лише тут."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    api_title: str = "AutoPulse AI API"
    api_version: str = "2.0.0"

    #: Який класифікатор використовувати: "sklearn" або "keyword".
    classifier_provider: str = "sklearn"
    #: Чи підміняти основний класифікатор резервним у разі збою.
    enable_fallback: bool = True
    #: Рік, відносно якого рахується вік автомобіля.
    current_year: int = 2026

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
