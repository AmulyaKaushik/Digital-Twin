import httpx

from app.core.config import settings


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
        _ = messages
        raise NotImplementedError("OpenRouter business logic is not implemented yet.")

    def build_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
        )
