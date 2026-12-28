"""Release tool. Produce the listening guide once, never upload a learner's voice."""

import argparse
import time
from pathlib import Path

import httpx

from app.core.config import Settings
from app.services.sarvam_tts import SarvamTextToSpeechService

SCRIPT = (
    "Choose a skill and a setting. Solve the problem, then explain how you got your answer. "
    "Change one number and predict what happens. Finally, try the same idea in a new situation."
)
OUTPUT = Path(__file__).resolve().parents[1] / "frontend/public/guide"
ROOT = "https://api.sarvam.ai/dubbing/jobs"


def check(response):
    if not response.is_success:
        raise SystemExit(f"Guide request failed (HTTP {response.status_code}). Check access and quota.")
    return response


def build(resume):
    key = Settings().sarvam_api_key.get_secret_value().strip()
    headers = {"api-subscription-key": key}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    source = OUTPUT / "en-IN.mp3"
    if not source.exists():
        source.write_bytes(SarvamTextToSpeechService(key).synthesize(SCRIPT, "en-IN").audio)
    targets = {"te-IN", "hi-IN"}
    with httpx.Client(timeout=45) as http:
        if not resume:
            job = check(
                http.post(
                    ROOT,
                    headers=headers,
                    json={
                        "src_lang": "en-IN",
                        "target_langs": sorted(targets),
                        "job_name": "PRAYOGA listening guide",
                        "voice_cloning": False,
                        "voice_id": "ishita",
                        "num_speakers": 1,
                        "export_options": ["audio"],
                        "register": "academic",
                    },
                )
            ).json()["data"]
            upload = job["upload_url"]
            if not upload.startswith("https://"):
                raise SystemExit("Expected secure upload URL")
            check(
                http.put(
                    upload,
                    content=source.read_bytes(),
                    headers={"Content-Type": "audio/mpeg", "x-ms-blob-type": "BlockBlob"},
                )
            )
            resume = job["job_id"]
            print("Resume status with --resume", resume, flush=True)
            check(http.post(f"{ROOT}/{resume}/start", headers=headers))
        for _ in range(20):
            time.sleep(8)
            exports = check(http.get(f"{ROOT}/{resume}/export-status", headers=headers)).json()["data"]["exports"]
            for item in exports:
                lang = item["target_language"]
                if lang not in targets or item["export_type"] != "audio":
                    continue
                if item["status"] == "failed":
                    raise SystemExit("Dub failed. Check Content Studio.")
                if item["status"] == "completed" and item["download_url"].startswith("https://"):
                    data = check(http.get(item["download_url"])).content
                    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
                        raise SystemExit("Unexpected audio format")
                    (OUTPUT / f"{lang}.wav").write_bytes(data)
                    targets.remove(lang)
            if not targets:
                print("Guide ready")
                return
        raise SystemExit("Exports pending. Resume this job instead of creating another.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume")
    try:
        build(parser.parse_args().resume)
    except httpx.HTTPError:
        raise SystemExit("Network error. Check Content Studio before retrying.") from None
