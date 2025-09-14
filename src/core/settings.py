from pydantic_settings import BaseSettings, SettingsConfigDict

AUTO_APPLY_MIGRATIONS: bool = True


class Settings(BaseSettings):
    environment: str
    database_url: str
    echo_sql: bool
    database_url: str
    AUTO_APPLY_MIGRATIONS: bool = True
    model_config = SettingsConfigDict(env_prefix="")
