from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Centralized app configuration. Pydantic validates types and required
    fields at startup, so a missing/misformatted .env fails fast and loudly
    instead of causing a confusing error deep in a request handler later.
    """

    port: int = 8000
    environment: str = "development"

    mongo_uri: str
    mongo_db_name: str = "resume_analyzer"

    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expires_minutes: int = 10080  # 7 days

    anthropic_api_key: str
    llm_model: str = "claude-sonnet-4-6"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
