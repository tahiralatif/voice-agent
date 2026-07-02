import io
from unittest.mock import patch

import pytest


def test_chat_empty_message(client):
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 400
    assert "cannot be empty" in response.json()["detail"].lower()


def test_chat_success(client):
    with patch("main.get_response") as mock_get_response:
        mock_get_response.return_value = "Hello! How can I help you?"
        response = client.post("/chat", json={"message": "Hi there"})
        assert response.status_code == 200
        assert response.json()["response"] == "Hello! How can I help you?"


def test_chat_missing_field(client):
    response = client.post("/chat", json={})
    assert response.status_code == 400


def test_speak_empty_text(client):
    response = client.post("/speak", json={"text": ""})
    assert response.status_code == 400
    assert "cannot be empty" in response.json()["detail"].lower()


def test_speak_success(client):
    fake_audio = b"fake_mp3_audio_data"
    with patch("main.synthesize") as mock_synthesize:
        mock_synthesize.return_value = fake_audio
        response = client.post("/speak", json={"text": "Hello world"})
        assert response.status_code == 200
        assert response.content == fake_audio
        assert response.headers["content-type"] == "audio/mpeg"


def test_speak_missing_field(client):
    response = client.post("/speak", json={})
    assert response.status_code == 400


def test_transcribe_empty_audio(client):
    response = client.post("/transcribe", files={"audio": ("test.wav", b"", "audio/wav")})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_transcribe_success(client):
    fake_audio = b"fake_wav_audio_data"
    with patch("main.transcribe") as mock_transcribe:
        mock_transcribe.return_value = "this is a test transcription"
        response = client.post(
            "/transcribe",
            files={"audio": ("test.wav", fake_audio, "audio/wav")},
        )
        assert response.status_code == 200
        assert response.json()["text"] == "this is a test transcription"


def test_voice_empty_audio(client):
    response = client.post("/voice", files={"audio": ("test.wav", b"", "audio/wav")})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_voice_full_pipeline(client):
    fake_audio_in = b"fake_wav_audio_data"
    fake_audio_out = b"fake_mp3_audio_data"
    with (
        patch("main.transcribe") as mock_transcribe,
        patch("main.get_response") as mock_get_response,
        patch("main.synthesize") as mock_synthesize,
    ):
        mock_transcribe.return_value = "what is the weather like"
        mock_get_response.return_value = "The weather is sunny today."
        mock_synthesize.return_value = fake_audio_out

        response = client.post(
            "/voice",
            files={"audio": ("test.wav", fake_audio_in, "audio/wav")},
        )
        assert response.status_code == 200
        assert response.content == fake_audio_out
        assert response.headers["content-type"] == "audio/mpeg"

        mock_transcribe.assert_called_once()
        mock_get_response.assert_called_once_with("what is the weather like")
        mock_synthesize.assert_called_once_with("The weather is sunny today.")


def test_transcribe_service_error(client):
    fake_audio = b"some_audio_data"
    with patch("main.transcribe") as mock_transcribe:
        mock_transcribe.side_effect = RuntimeError("Speechmatics API error")
        response = client.post(
            "/transcribe",
            files={"audio": ("test.wav", fake_audio, "audio/wav")},
        )
        assert response.status_code == 500
        assert "Speechmatics API error" in response.json()["detail"]


def test_chat_service_error(client):
    with patch("main.get_response") as mock_get_response:
        mock_get_response.side_effect = RuntimeError("Groq API error")
        response = client.post("/chat", json={"message": "hello"})
        assert response.status_code == 500
        assert "Groq API error" in response.json()["detail"]


def test_speak_service_error(client):
    with patch("main.synthesize") as mock_synthesize:
        mock_synthesize.side_effect = RuntimeError("Deepgram API error")
        response = client.post("/speak", json={"text": "hello"})
        assert response.status_code == 500
        assert "Deepgram API error" in response.json()["detail"]
