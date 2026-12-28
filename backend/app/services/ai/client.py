"""Shared async HTTP client for Sarvam: authentication, timeouts, retries and error mapping."""

import asyncio
import logging
from collections.abc import Awaitable, Callable

import httpx

from app.core.config import Settings
from app.core.errors import AIError

BASE_URL = "https://api.sarvam.ai"
RETRY_STATUSES = {429, 500, 502, 503}

logger = logging.getLogger("uvicorn.error")


def error_for_status(status: int) -> tuple[str, str, int]:
    if status in (401, 403):
        return "invalid_key", "Sarvam rejected the API key.", 502
    if status == 402:
        return "no_credits", "The Sarvam account has no credits left.", 502
    if status == 429:
        return "provider_rate_limited", "Sarvam rate limit reached. Try again shortly.", 429
    if status in (400, 404, 413, 422):
        return "rejected", "Sarvam rejected the request.", 502
    return "upstream_error", f"Sarvam returned HTTP {status}.", 502


class SarvamClient:
    def __init__(
        self,
        settings: Settings,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ):
        self.settings = settings
        self._key = settings.sarvam_api_key.get_secret_value().strip()
        self._transport = transport
        self._sleep = sleep

    @property
    def transport(self) -> httpx.AsyncBaseTransport | None:
        return self._transport

    def require_key(self) -> None:
        if not self._key:
            raise AIError("not_configured", "SARVAM_API_KEY is not set. Add it to backend/.env.", 503)
        if not self._key.isascii():
            raise AIError("invalid_key", "SARVAM_API_KEY contains unexpected characters.")

    async def post(self, path: str, **kwargs) -> httpx.Response:
        return await self.request("POST", path, **kwargs)

    async def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        self.require_key()
        attempts = 1 if path.startswith("/doc-ai/") else 1 + max(0, self.settings.ai_max_retries)
        timeout = httpx.Timeout(self.settings.ai_request_timeout_seconds, connect=5.0)
        async with httpx.AsyncClient(base_url=BASE_URL, timeout=timeout, transport=self._transport) as client:
            for attempt in range(1, attempts + 1):
                can_retry = attempt < attempts
                try:
                    response = await client.request(method, path, headers={"api-subscription-key": self._key}, **kwargs)
                except (httpx.ConnectError, httpx.ConnectTimeout):
                    if can_retry:
                        await self._sleep(0.5)
                        continue
                    raise AIError("unreachable", "Could not connect to Sarvam.") from None
                except httpx.TimeoutException:
                    raise AIError("timeout", "Sarvam took too long to respond.", 504) from None
                except httpx.HTTPError:
                    raise AIError("unreachable", "The request to Sarvam failed.") from None
                if response.is_success:
                    return response
                if response.status_code in RETRY_STATUSES and can_retry:
                    await self._sleep(1.0)
                    continue
                raise self._failure(path, response)
        raise AssertionError("unreachable")

    def _failure(self, path: str, response: httpx.Response) -> AIError:
        try:
            detail = response.json()["error"]
            upstream = str(detail.get("code", "provider_error"))
            request_id = detail.get("request_id")
        except (ValueError, KeyError, TypeError, AttributeError):
            upstream, request_id = "unreadable error body", None
        logger.warning(
            "Sarvam %s failed status=%s request_id=%s %s",
            path,
            response.status_code,
            request_id,
            upstream.replace(self._key, "***")[:300],
        )
        return AIError(*error_for_status(response.status_code), request_id=request_id)
