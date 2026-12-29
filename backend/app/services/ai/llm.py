"""Sarvam 105B with JSON-schema structured output.

API reference: https://docs.sarvam.ai/api-reference/chat/chat-completions-v2
"""

import json
import logging
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from app.core.errors import AIError
from app.services.ai.client import SarvamClient
from app.services.usage import AIAction

PATH = "/v2/chat/completions"
logger = logging.getLogger("uvicorn.error")

T = TypeVar("T", bound=BaseModel)


def strict_schema(model: type[BaseModel]) -> dict:
    """Pydantic schema with additionalProperties disabled and every field required."""

    def tighten(node):
        if isinstance(node, dict):
            # "title" and "default" are annotations only on schema nodes, not on the properties map.
            if "type" in node:
                node.pop("title", None)
                node.pop("default", None)
            if node.get("type") == "object" and "properties" in node:
                node["additionalProperties"] = False
                node["required"] = list(node["properties"])
            for value in node.values():
                tighten(value)
        elif isinstance(node, list):
            for item in node:
                tighten(item)

    schema = model.model_json_schema()
    tighten(schema)
    return schema


class SarvamLLMService:
    def __init__(self, client: SarvamClient):
        self.client = client

    async def complete(
        self,
        action: AIAction,
        feature: str,
        system: str,
        user: str,
        output: type[T],
        *,
        temperature: float = 0.3,
        max_tokens: int = 1200,
    ) -> tuple[T, str | None]:
        """Return a validated instance of `output` and the Sarvam completion id."""
        self.client.require_key()
        settings = self.client.settings
        effort = settings.sarvam_llm_reasoning_effort
        payload = {
            "model": settings.sarvam_llm_model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": output.__name__, "schema": strict_schema(output), "strict": True},
            },
            "temperature": temperature,
            # Reasoning tokens count against max_tokens, so leave headroom when reasoning is on.
            "max_tokens": max_tokens if effort == "none" else max_tokens + 3000,
            "reasoning_effort": None if effort == "none" else effort,
        }
        with action.call("llm", feature, settings.sarvam_llm_model) as record:
            response = await self.client.post(PATH, json=payload)
            try:
                data = response.json()
                usage = data.get("usage") or {}
                record.prompt_tokens = usage.get("prompt_tokens")
                record.completion_tokens = usage.get("completion_tokens")
                choice = data["choices"][0]
                if choice.get("finish_reason") != "stop":
                    raise ValueError(f"finish_reason={choice.get('finish_reason')}")
                result = output.model_validate(json.loads(choice["message"]["content"]))
            except (ValueError, KeyError, TypeError, IndexError, ValidationError) as error:
                # ValidationError text can echo model content, so only our own ValueError text is logged.
                detail = str(error)[:60] if str(error).startswith("finish_reason") else type(error).__name__
                logger.warning("Sarvam LLM %s returned unusable output: %s", feature, detail)
                raise AIError("invalid_response", "Sarvam returned an unusable answer.") from None
        logger.info(
            "Sarvam LLM ok feature=%s model=%s id=%s tokens=%s+%s",
            feature,
            settings.sarvam_llm_model,
            data.get("id"),
            record.prompt_tokens,
            record.completion_tokens,
        )
        return result, data.get("id")
