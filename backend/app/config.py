"""Configuration management for the application"""

from pydantic_settings import BaseSettings
from pathlib import Path
import os


class Settings(BaseSettings):
    """Application configuration"""

    # App metadata
    app_name: str = "食品标签审核助手"
    app_version: str = "0.1.0"
    debug: bool = False

    # Backend
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    # Database
    database_url: str = "sqlite:///./data/audit.db"
    database_echo: bool = False

    # OCR Configuration
    ocr_engine: str = "paddleocr"
    ocr_model: str = "ch"  # Chinese model
    ocr_use_gpu: bool = False
    ocr_gpu_id: int = 0

    # LLM Configuration
    llm_config_path: str = "config/llm_config.json"

    # Rules Configuration
    rules_config_path: str = "config/rules/default_rules.json"

    # Logging
    log_level: str = "INFO"
    log_dir: str = "logs"
    max_log_file_size: int = 10485760  # 10MB
    backup_log_count: int = 5

    # Paths
    base_dir: Path = Path(__file__).parent.parent.parent
    config_dir: Path = base_dir / "config"
    data_dir: Path = base_dir / "data"
    logs_dir: Path = base_dir / "logs"

    # Security
    secret_key: str = "your-secret-key-change-in-production"
    keyring_service_name: str = "foodlabel-audit"

    class Config:
        env_file = ".env"
        case_sensitive = False

    def ensure_directories(self):
        """Create necessary directories if they don't exist"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
settings.ensure_directories()
