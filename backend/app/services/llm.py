import logging

import httpx

from app.core.config import settings
from app.core.exceptions import OpenRouterError

logger = logging.getLogger(__name__)


class OpenRouterClient:
    def __init__(
        self,
        api_key: str = settings.openrouter_api_key,
        base_url: str = settings.openrouter_base_url,
        model: str = settings.openrouter_model,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    async def complete(self, messages: list[dict[str, str]]) -> str:
        """Send a chat completion request to OpenRouter and return the response content."""
        async with self.build_client() as client:
            try:
                response = await client.post(
                    "/chat/completions",
                    json={
                        "model": self.model,
                        "messages": messages,
                    },
                    timeout=30.0,
                )
            except httpx.TimeoutException as exc:
                raise OpenRouterError("OpenRouter request timed out.") from exc
            except httpx.HTTPError as exc:
                raise OpenRouterError(f"OpenRouter request failed: {exc}") from exc

        if response.status_code != 200:
            logger.error(
                "OpenRouter returned status %d: %s",
                response.status_code,
                response.text[:500],
            )
            raise OpenRouterError(
                f"OpenRouter returned non-200 status: {response.status_code}"
            )

        try:
            data = response.json()
        except ValueError as exc:
            raise OpenRouterError("OpenRouter returned invalid JSON.") from exc

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise OpenRouterError(
                "OpenRouter response missing expected choices structure."
            ) from exc

        return content

    def build_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
