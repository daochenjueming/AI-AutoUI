"""Ollama local HTTP server adapter"""

import aiohttp
import asyncio
import time
from typing import Dict, Any
from services.llm.base import BaseLLMProvider, LLMResponse, LLMUsage
from utils.logger import logger


class OllamaAdapter(BaseLLMProvider):
    """Ollama local HTTP server adapter"""

    def __init__(self, name: str, model: str, config: Dict[str, Any]):
        """Initialize Ollama adapter"""
        super().__init__(name, model, config)
        self.base_url = config.get("base_url", "http://127.0.0.1:11434")

    async def call(
        self,
        prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.2,
    ) -> LLMResponse:
        """
        Call Ollama local model

        Args:
            prompt: Input prompt
            max_tokens: Maximum output tokens
            temperature: Sampling temperature

        Returns:
            LLMResponse with generated text
        """
        start_time = time.time()

        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "temperature": temperature,
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response:
                    if response.status != 200:
                        error_data = await response.text()
                        raise RuntimeError(
                            f"Ollama API error: {response.status} - {error_data}"
                        )

                    data = await response.json()

            result_text = data.get("response", "")
            total_tokens = (
                data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
            )

            self._log_success("call", total_tokens)

            return LLMResponse(
                text=result_text,
                usage=LLMUsage(
                    prompt_tokens=data.get("prompt_eval_count"),
                    completion_tokens=data.get("eval_count"),
                    total_tokens=total_tokens,
                ),
                processing_time_ms=self._calculate_processing_time(start_time),
            )

        except Exception as e:
            self._log_error("call", e)
            raise

    async def test_connection(self) -> bool:
        """
        Test connection to Ollama server

        Returns:
            True if connection successful
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/api/tags",
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response:
                    success = response.status == 200
                    if success:
                        self._log_success("test_connection")
                    else:
                        self._log_error(
                            "test_connection", Exception(f"Status: {response.status}")
                        )
                    return success

        except Exception as e:
            self._log_error("test_connection", e)
            return False
