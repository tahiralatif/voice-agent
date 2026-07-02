import io
import warnings

from speechmatics.client import WebsocketClient
from speechmatics.models import ConnectionSettings, TranscriptionConfig, ServerMessageType
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from config import require_env
from core.logger import logger

warnings.filterwarnings("ignore", category=DeprecationWarning)

TRANSCRIPTION_TIMEOUT = 30


def transcribe(audio_bytes: bytes) -> str:
    api_key = require_env("SPEECHMATICS_API_KEY")

    connection_settings = ConnectionSettings(
        url="wss://eu.rt.speechmatics.com/v2/en",
        auth_token=api_key,
    )

    transcript_parts = []

    def handle_transcript(msg):
        if "metadata" in msg and "transcript" in msg["metadata"]:
            text = msg["metadata"]["transcript"]
            if text:
                transcript_parts.append(text)

    client = WebsocketClient(connection_settings)
    client.add_event_handler(ServerMessageType.AddTranscript, handle_transcript)

    config = TranscriptionConfig(language="en", enable_partials=False)

    audio_stream = io.BytesIO(audio_bytes)

    _transcribe_with_retry(client=client, audio_stream=audio_stream, config=config)

    result = " ".join(transcript_parts).strip()
    logger.info("Transcription complete: %s characters", len(result))
    return result


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(2),
    retry=retry_if_exception_type(RuntimeError),
    reraise=True,
    before_sleep=lambda retry_state: logger.warning(
        "Speechmatics transcription failed (attempt %d), retrying in 2s...",
        retry_state.attempt_number,
    ),
)
def _transcribe_with_retry(client, audio_stream, config):
    audio_stream.seek(0)
    logger.info("Starting Speechmatics transcription attempt")
    try:
        client.run_synchronously(audio_stream, config, timeout=TRANSCRIPTION_TIMEOUT)
    except Exception as e:
        raise RuntimeError(f"Speechmatics transcription failed: {e}") from e
