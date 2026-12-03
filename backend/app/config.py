from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_api_key: str = "demo_key"
    llm_model: str = "llama-3.1-8b-instant"
    deepgram_api_key: str = ""
    tts_api_key: str = ""
    env: str = "development"
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
