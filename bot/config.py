import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    telegram_bot_token: str
    openai_api_key: str
    openai_model: str
    backend_url: str

    @classmethod
    def from_env(cls) -> 'Config':
        """Load configuration from environment variables."""
        load_dotenv()
        
        telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        if not telegram_bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
        
        openai_api_key = os.getenv('OPENAI_API_KEY')
        if not openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        openai_model = os.getenv('OPENAI_MODEL', 'gpt-4o')
        backend_url = os.getenv('BACKEND_URL', 'http://localhost:8000')
        
        return cls(
            telegram_bot_token=telegram_bot_token,
            openai_api_key=openai_api_key,
            openai_model=openai_model,
            backend_url=backend_url
        )

    def validate(self) -> bool:
        """Validate the configuration."""
        if not self.telegram_bot_token:
            raise ValueError("Telegram bot token is required")
        if not self.openai_api_key:
            raise ValueError("OpenAI API key is required")
        if not self.backend_url:
            raise ValueError("Backend URL is required")
        return True
