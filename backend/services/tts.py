from deepgram import DeepgramClient
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from config import require_env, require_non_empty
from core.logger import logger

MAX_TEXT_LENGTH = 5000
DEEPGRAM_TIMEOUT = 15


def synthesize(text: str) -> bytes:
    require_non_empty(text, "Text to synthesize")
    if len(text) > MAX_TEXT_LENGTH:
        raise ValueError(
            f"Text too long: {len(text)} characters, maximum is {MAX_TEXT_LENGTH}"
        )

    api_key = require_env("DEEPGRAM_API_KEY")

    audio_bytes = _synthesize_with_retry(text=text, api_key=api_key)

    logger.info("TTS complete: %d bytes for %d characters", len(audio_bytes), len(text))
    return audio_bytes


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(2),
    retry=retry_if_exception_type(RuntimeError),
    reraise=True,
    before_sleep=lambda retry_state: logger.warning(
        "Deepgram TTS failed (attempt %d), retrying in 2s...",
        retry_state.attempt_number,
    ),
)
def _synthesize_with_retry(text: str, api_key: str) -> bytes:
    logger.info("Starting Deepgram TTS request")

    client = DeepgramClient(api_key=api_key)

    audio_chunks = bytearray()
    try:
        for chunk in client.speak.v1.audio.generate(text=text):
            audio_chunks.extend(chunk)
    except Exception as e:
        raise RuntimeError(f"Deepgram TTS failed: {e}") from e

    if not audio_chunks:
        raise RuntimeError("Deepgram TTS returned empty audio data")

    return bytes(audio_chunks)
