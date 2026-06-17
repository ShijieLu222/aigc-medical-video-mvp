from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    STORAGE_ROOT: str = "./storage"

    IMAGE_PROVIDER: str = "mock"
    IMAGE_API_KEY: str = ""
    IMAGE_API_BASE: str = ""
    IMAGE_VISION_MODEL: str = "gpt-4o"
    IMAGE_GENERATION_MODEL: str = "dall-e-3"

    VIDEO_PROVIDER: str = "mock"
    VIDEO_API_KEY: str = ""
    VIDEO_API_BASE: str = ""
    VIDEO_MODEL: str = ""

    VOICE_PROVIDER: str = "mock"
    VOICE_API_KEY: str = ""
    VOICE_API_BASE: str = ""
    VOICE_TTS_MODEL: str = ""
    VOICE_ASR_MODEL: str = ""

    OCR_PROVIDER: str = "mock"


settings = Settings()
