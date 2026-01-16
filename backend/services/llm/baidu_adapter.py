"""Baidu Wenxin (ERNIE) adapter"""

import aiohttp
import time
import json
from typing import Dict, Any, Optional
from services.llm.base import BaseLLMProvider, LLMResponse, LLMUsage
from utils.crypto import get_api_key
from utils.logger import logger


class BaiduAdapter(BaseLLMProvider):
    """Baidu Wenxin (ERNIE) API adapter"""

    def __init__(self, name: str, model: str, config: Dict[str, Any]):
        """Initialize Baidu adapter"""
        super().__init__(name, model, config)
        self.base_url = config.get("base_url", "https://aip.baidubce.com")
        self.api_key: Optional[str] = None
        self.access_token: Optional[str] = None

    async def _get_api_key(self) -> str:
        """Get API key from keyring"""
        if not self.api_key:
            self.api_key = get_api_key(self.name)
            if not self.api_key:
                raise ValueError(f"No API key found for {self.name}")
        return self.api_key

    async def _get_access_token(self) -> str:
        """
        Get access token using API key and secret key

        Note: For Baidu, the secret_key should also be stored in keyring
        """
        if self.access_token:
            return self.access_token

        api_key = await self._get_api_key()
        secret_key = get_api_key(f"{self.name}_secret")

        if not secret_key:
            logger.warning("Baidu secret key not found in keyring")
            secret_key = ""

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/oauth/2.0/token",
                    params={
                        "grant_type": "client_credentials",
                        "client_id": api_key,
                        "client_secret": secret_key,
                    },
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as response:
                    if response.status != 200:
                        raise RuntimeError(
                            f"Failed to get access token: {response.status}"
                        )

                    data = await response.json()
                    self.access_token = data.get("access_token")

                    if not self.access_token:
                        raise RuntimeError("No access token in response")

                    return self.access_token

        except Exception as e:
            self._log_error("get_access_token", e)
            raise

    async def call(
        self,
        prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.2,
    ) -> LLMResponse:
        """
        Call Baidu Wenxin API

        Args:
            prompt: Input prompt
            max_tokens: Maximum output tokens
            temperature: Sampling temperature

        Returns:
            LLMResponse with generated text
        """
        start_time = time.time()

        try:
            access_token = await self._get_access_token()

            payload = {
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "top_p": 0.8,
                "penalty_score": 1.0,
                "max_output_tokens": max_tokens,
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/{self.model}",
                    params={"access_token": access_token},
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response:
                    if response.status != 200:
                        error_data = await response.text()
                        raise RuntimeError(
                            f"Baidu API error: {response.status} - {error_data}"
                        )

                    data = await response.json()

                    if data.get("error_code"):
                        raise RuntimeError(
                            f"Baidu API error: {data.get('error_msg')}"
                        )

            result_text = data.get("result", "")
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
        Test connection to Baidu API

        Returns:
            True if connection successful
        """
        try:
            await self._get_access_token()
            self._log_success("test_connection")
            return True
        except Exception as e:
            self._log_error("test_connection", e)
            return False
