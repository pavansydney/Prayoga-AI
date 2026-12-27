"""Make real Sarvam text-to-speech calls for the demo question in all three languages.

Run from backend/:  .venv\\Scripts\\python -m scripts.verify_sarvam_tts
Uses a few hundred characters of Sarvam credit. Never prints the API key.
"""

import sys

from app.content.catalog import CHALLENGE_BY_ID
from app.content.schema import LANGUAGES
from app.services.sarvam_tts import SPEAKERS, TTS_URL, SpeechError, get_tts_service


def main() -> int:
    challenge = CHALLENGE_BY_ID["unit-rates-f"]
    service = get_tts_service()
    failures = 0
    print(f"POST {TTS_URL}  model={service.model}")
    for language in LANGUAGES:
        text = f"{challenge.context.get(language)} {challenge.question.get(language)}"
        try:
            speech = service.synthesize(text, language)
        except SpeechError as error:
            failures += 1
            print(f"FAILED {language}: {error.code}: {error.message} request_id={error.request_id}")
            continue
        print(
            f"OK     {language}: speaker={SPEAKERS[language]} mp3_bytes={len(speech.audio)} "
            f"request_id={speech.request_id}"
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
