from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Keys
    openrouter_api_key: str
    openrouter_model: str = "openai/gpt-4o-mini"
    huggingface_api_key: str
    huggingface_image_model: str = "black-forest-labs/FLUX.1-Krea-dev"
    huggingface_provider: Optional[str] = None
    openai_api_key: Optional[str] = None
    youtube_api_key: str
    n8n_webhook_url: str
    frontend_base_url: str = "http://localhost:3000"
    x_client_id: Optional[str] = None
    x_redirect_uri: Optional[str] = None
    instagram_app_id: Optional[str] = None
    instagram_app_secret: Optional[str] = None
    instagram_redirect_uri: Optional[str] = None

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/social_media_poster"

    # Application
    debug: bool = False
    secret_key: str = "your-secret-key-here"

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
