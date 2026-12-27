"""Optional side-by-side reading aid. Never translate a student submission."""
from collections import Counter

from app.core.errors import AIError
from app.engines.narrative import FORBIDDEN, numbers_in
from app.services.ai.client import SarvamClient
from app.services.usage import AIAction


async def translate_question(client: SarvamClient, action: AIAction, text: str, source: str, target: str) -> str:
    client.require_key()
    model = "sarvam-translate:v1"
    with action.call("translation", "question", model) as record:
        record.characters = len(text)
        response = await client.post("/translate", json={
            "input": text, "source_language_code": source, "target_language_code": target,
            "model": model, "mode": "formal", "numerals_format": "international",
        })
        try:
            result = response.json()["translated_text"]
            if not isinstance(result, str) or not result.strip() or len(result) > 1500 or FORBIDDEN.search(result):
                raise ValueError
            if Counter(numbers_in(result)) != Counter(numbers_in(text)):
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise AIError("invalid_response", "Could not verify the translation.", 502) from None
        return result.strip()
