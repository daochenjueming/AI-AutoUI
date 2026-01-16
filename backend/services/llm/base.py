"""Base LLM provider interface"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from pydantic import BaseModel
import time
from utils.logger import logger


class LLMUsage(BaseModel):
    """LLM API usage statistics"""
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None


class LLMResponse(BaseModel):
    """Standard LLM response format"""
    text: str
    usage: Optional[LLMUsage] = None
    processing_time_ms: float


class BaseLLMProvider(ABC):
    """
    Abstract base class for LLM providers

    All LLM adapters should inherit from this class and implement
    the required methods.
    """

    def __init__(self, name: str, model: str, config: Dict[str, Any]):
        """
        Initialize LLM provider

        Args:
            name: Provider name (e.g., "openai", "ollama")
            model: Model name
            config: Provider configuration
        """
        self.name = name
        self.model = model
        self.config = config
        self.timeout = config.get("timeout_seconds", 30)
        logger.info(f"Initialized {name} LLM provider with model: {model}")

    @abstractmethod
    async def call(
        self,
        prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.2,
    ) -> LLMResponse:
        """
        Call LLM with prompt

        Args:
            prompt: Input prompt
            max_tokens: Maximum output tokens
            temperature: Sampling temperature

        Returns:
            LLMResponse with generated text and usage stats
        """
        pass

    @abstractmethod
    async def test_connection(self) -> bool:
        """
        Test connection to LLM service

        Returns:
            True if connection successful
        """
        pass

    def _calculate_processing_time(self, start_time: float) -> float:
        """Calculate processing time in milliseconds"""
        return (time.time() - start_time) * 1000

    def _log_error(self, operation: str, error: Exception):
        """Log LLM operation error"""
        logger.error(f"{self.name} {operation} failed: {str(error)}")

    def _log_success(self, operation: str, tokens: Optional[int] = None):
        """Log successful LLM operation"""
        if tokens:
            logger.debug(f"{self.name} {operation} success - {tokens} tokens")
        else:
            logger.debug(f"{self.name} {operation} success")
