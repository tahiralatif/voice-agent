from unittest.mock import MagicMock, patch

import pytest


def test_get_response_empty_message():
    from agents.agent import get_response

    with pytest.raises(ValueError, match="User message cannot be empty"):
        get_response("")


def test_get_response_whitespace_only():
    from agents.agent import get_response

    with pytest.raises(ValueError, match="User message cannot be empty"):
        get_response("   ")


def test_get_response_missing_api_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    from agents.agent import get_response

    with pytest.raises(ValueError, match="GROQ_API_KEY not set"):
        get_response("hello")


def test_get_response_api_failure(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    with patch("agents.agent.create_agent") as mock_create_agent:
        mock_agent = MagicMock()
        mock_create_agent.return_value = mock_agent
        mock_agent.invoke.side_effect = Exception("Groq API error")

        from agents.agent import get_response

        with pytest.raises(RuntimeError, match="Groq agent failed"):
            get_response("hello")


def test_get_response_success(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    with patch("agents.agent.create_agent") as mock_create_agent:
        mock_agent = MagicMock()
        mock_create_agent.return_value = mock_agent

        mock_message = MagicMock()
        mock_message.content = "Hello! How can I help you?"
        mock_agent.invoke.return_value = {"messages": [mock_message]}

        from agents.agent import get_response

        result = get_response("Hi")
        assert result == "Hello! How can I help you?"
