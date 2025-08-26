import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
load_dotenv()
@dataclass
class AIConfig:
    """Configuration for AI API providers"""
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    
    def __post_init__(self):
        # Load from environment variables
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
    
    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key)
    
    @property
    def has_anthropic(self) -> bool:
        return bool(self.anthropic_api_key)
    
    @property
    def has_google(self) -> bool:
        return bool(self.google_api_key)
    
    @property
    def has_any_api(self) -> bool:
        return self.has_openai or self.has_anthropic or self.has_google

# Global config instance
ai_config = AIConfig()