from unittest.mock import MagicMock, patch

import pytest


def test_transcribe_missing_api_key(monkeypatch):
    monkeypatch.delenv("SPEECHMATICS_API_KEY", raising=False)
    from services.stt import transcribe

    with pytest.raises(ValueError, match="SPEECHMATICS_API_KEY not set"):
        transcribe(b"audio data")


def test_transcribe_api_failure(monkeypatch):
    monkeypatch.setenv("SPEECHMATICS_API_KEY", "test-key")

    with (
        patch("services.stt.WebsocketClient") as mock_client_class,
        patch("services.stt.TranscriptionConfig"),
        patch("services.stt.ConnectionSettings"),
    ):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.run_synchronously.side_effect = Exception("connection lost")

        from services.stt import transcribe

        with pytest.raises(RuntimeError, match="Speechmatics transcription failed"):
            transcribe(b"audio data")


def test_transcribe_empty_transcript(monkeypatch):
    monkeypatch.setenv("SPEECHMATICS_API_KEY", "test-key")

    with (
        patch("services.stt.WebsocketClient") as mock_client_class,
        patch("services.stt.TranscriptionConfig"),
        patch("services.stt.ConnectionSettings"),
    ):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        from services.stt import transcribe

        result = transcribe(b"audio data")
        assert result == ""


def test_transcribe_success(monkeypatch):
    monkeypatch.setenv("SPEECHMATICS_API_KEY", "test-key")

    with (
        patch("services.stt.WebsocketClient") as mock_client_class,
        patch("services.stt.TranscriptionConfig"),
        patch("services.stt.ConnectionSettings"),
    ):
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        def capture_handler(_, handler):
            handler({"metadata": {"transcript": "hello world"}})
            handler({"metadata": {"transcript": "how are you"}})

        mock_client.add_event_handler.side_effect = capture_handler

        from services.stt import transcribe

        result = transcribe(b"audio data")
        assert result == "hello world how are you"
