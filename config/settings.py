from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    whatsapp_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_verify_token: str = "botc_verify"
    app_env: str = "development"
    database_url: str = "sqlite+aiosqlite:///./botc.db"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
