"""OpenAI LLM adapter"""

import aiohttp
import asyncio
import time
import json
from typing import Dict, Any, Optional
from services.llm.base import BaseLLMProvider, LLMResponse, LLMUsage
from utils.crypto import get_api_key
from utils.logger import logger


class OpenAIAdapter(BaseLLMProvider):
    """OpenAI API adapter"""

    def __init__(self, name: str, model: str, config: Dict[str, Any]):
        """Initialize OpenAI adapter"""
        super().__init__(name, model, config)
        self.base_url = config.get("base_url", "https://api.openai.com/v1")
        self.api_key: Optional[str] = None

    async def _get_api_key(self) -> str:
        """Get API key from keyring"""
        if not self.api_key:
            self.api_key = get_api_key(self.name)
            if not self.api_key:
                raise ValueError(f"No API key found for {self.name}")
        return self.api_key

    async def call(
        self,
        prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.2,
    ) -> LLMResponse:
        """
        Call OpenAI API

        Args:
            prompt: Input prompt
            max_tokens: Maximum output tokens
            temperature: Sampling temperature

        Returns:
            LLMResponse with generated text
        """
        start_time = time.time()

        try:
            api_key = await self._get_api_key()

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": temperature,
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response:
                    if response.status != 200:
                        error_data = await response.text()
                        raise RuntimeError(
                            f"OpenAI API error: {response.status} - {error_data}"
                        )

                    data = await response.json()

            result_text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})

            self._log_success("call", usage.get("total_tokens"))

            return LLMResponse(
                text=result_text,
                usage=LLMUsage(
                    prompt_tokens=usage.get("prompt_tokens"),
                    completion_tokens=usage.get("completion_tokens"),
                    total_tokens=usage.get("total_tokens"),
                ),
                processing_time_ms=self._calculate_processing_time(start_time),
            )

        except Exception as e:
            self._log_error("call", e)
            raise

    async def test_connection(self) -> bool:
        """
        Test connection to OpenAI API

        Returns:
            True if connection successful
        """
        try:
            api_key = await self._get_api_key()

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }

            # Use a simple model list endpoint to test connection
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/models",
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response:
                    success = response.status == 200
                    self._log_success("test_connection") if success else self._log_error(
                        "test_connection", Exception(f"Status: {response.status}")
                    )
                    return success

        except Exception as e:
            self._log_error("test_connection", e)
            return False
