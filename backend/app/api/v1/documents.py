"""One receipt, one numeric line. No uploaded document or provider result is persisted."""

import asyncio
import json
import re
import struct
import zlib

from fastapi import APIRouter, Depends, File, UploadFile
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.database import get_db
from app.core.errors import AIError
from app.core.security import current_profile
from app.models import StudentProfile
from app.schemas.studio import ReceiptLine
from app.services.ai.deps import get_ai_settings, get_llm
from app.services.ai.llm import SarvamLLMService
from app.services.usage import AIAction, single_flight

router = APIRouter(tags=["documents"])
LIMIT = 3 * 1024 * 1024
BASE = "/doc-ai/v1/job"
SCHEMA = {
    "type": "object",
    "properties": {
        "count": {"type": "integer", "description": "Quantity of first item bought in multiple units, 0 if absent"},
        "total": {"type": "number", "description": "Line total INR for that quantity, not unit price or bill total"},
    },
}


def clean_png(raw: bytes) -> bytes:
    """Only accept bounded PNGs. Drop all ancillary chunks, including location and text."""
    error = AIError("unsupported_image", "Choose a smaller receipt photo.", 422)
    if len(raw) > LIMIT or not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise error
    data = bytearray(raw[:8])
    pos = 8
    seen_pixels = False
    while pos + 12 <= len(raw):
        size, kind = struct.unpack_from(">I4s", raw, pos)
        end = pos + 12 + size
        if end > len(raw) or zlib.crc32(raw[pos + 4:end - 4]) != int.from_bytes(raw[end - 4:end], "big"):
            raise error
        if pos == 8 or kind == b"IHDR":
            if pos != 8 or kind != b"IHDR" or size != 13:
                raise error
            width, height = struct.unpack_from(">II", raw, pos + 8)
            if not (0 < width <= 2048 and 0 < height <= 2048):
                raise error
        if kind in (b"IHDR", b"PLTE", b"IDAT", b"IEND"):
            data.extend(raw[pos:end])
        seen_pixels |= kind == b"IDAT" and size > 0
        if kind == b"IEND" and not size and seen_pixels:
            return bytes(data)
        pos = end
    raise error


async def extract_line(llm: SarvamLLMService, action: AIAction, image: bytes) -> ReceiptLine:
    llm.client.require_key()

    async def fetch(method: str, endpoint: str, **kwargs):
        service = "document" if method == "POST" else "document_read"
        with action.call(service, endpoint.split("/")[-1], "sarvam-vision"):
            response = await llm.client.request(method, BASE + endpoint, **kwargs)
            result = response.json()
            if not isinstance(result, dict):
                raise ValueError
            return result

    try:
        job = await fetch("POST", "/extract", files={"file": ("receipt.png", image, "image/png")},
                          data={"schema": json.dumps(SCHEMA), "mode": "basic", "output_format": "json"})
        key = job["job_id"]
        if not re.fullmatch("[a-zA-Z0-9_-]{1,100}", key):
            raise ValueError
        for delay in (2, 3, 5, 5, 5, 5, 5, 5):
            await asyncio.sleep(delay)
            status = (await fetch("GET", f"/{key}/status"))["status"]
            if status == "completed":
                result = await fetch("GET", f"/{key}/results")
                return ReceiptLine.model_validate(result["result"])
            if status in {"partially_completed", "failed", "rejected"}:
                raise ValueError
    except (TypeError, ValueError, KeyError, ValidationError):
        raise AIError("receipt_line", "No usable purchase line was found.", 422) from None
    raise AIError("timeout", "Document processing took too long.", 504)


@router.post("/discover/receipt", response_model=ReceiptLine)
async def receipt(file: UploadFile = File(...), profile: StudentProfile = Depends(current_profile),
                  db: Session = Depends(get_db), llm: SarvamLLMService = Depends(get_llm),
                  settings: Settings = Depends(get_ai_settings)):
    if not settings.document_ai_enabled:
        raise AIError("disabled", "Receipt scanning is disabled.", 503)
    with single_flight("receipt", profile.id):
        image = clean_png(await file.read(LIMIT + 1))
        try:
            return await asyncio.wait_for(extract_line(llm, AIAction(db, profile.id, settings), image), 65)
        except TimeoutError:
            raise AIError("timeout", "Receipt processing took too long.", 504) from None
