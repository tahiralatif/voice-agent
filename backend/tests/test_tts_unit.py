from unittest.mock import MagicMock, patch

import pytest


def test_synthesize_empty_text():
    from services.tts import synthesize

    with pytest.raises(ValueError, match="Text to synthesize cannot be empty"):
        synthesize("")


def test_synthesize_whitespace_only():
    from services.tts import synthesize

    with pytest.raises(ValueError, match="Text to synthesize cannot be empty"):
        synthesize("   ")


def test_synthesize_missing_api_key(monkeypatch):
    monkeypatch.delenv("DEEPGRAM_API_KEY", raising=False)
    from services.tts import synthesize

    with pytest.raises(ValueError, match="DEEPGRAM_API_KEY not set"):
        synthesize("hello")


def test_synthesize_api_failure(monkeypatch):
    monkeypatch.setenv("DEEPGRAM_API_KEY", "test-key")

    with patch("services.tts.DeepgramClient") as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_generate = MagicMock()
        mock_client.speak.v1.audio.generate.return_value = mock_generate
        mock_generate.__iter__.side_effect = Exception("API error")

        from services.tts import synthesize

        with pytest.raises(RuntimeError, match="Deepgram TTS failed"):
            synthesize("hello")


def test_synthesize_empty_response(monkeypatch):
    monkeypatch.setenv("DEEPGRAM_API_KEY", "test-key")

    with patch("services.tts.DeepgramClient") as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.speak.v1.audio.generate.return_value = iter([])

        from services.tts import synthesize

        with pytest.raises(RuntimeError, match="Deepgram TTS returned empty audio data"):
            synthesize("hello")


def test_synthesize_success(monkeypatch):
    monkeypatch.setenv("DEEPGRAM_API_KEY", "test-key")

    expected_audio = b"fake_mp3_data"

    with patch("services.tts.DeepgramClient") as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.speak.v1.audio.generate.return_value = iter([expected_audio])

        from services.tts import synthesize

        result = synthesize("hello world")
        assert result == expected_audio
