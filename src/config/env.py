from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """application base settings"""

    model_base_url: str
    model_name: str

    model_config = SettingsConfigDict(env_file=".env")


settings = AppSettings() # type: ignore
