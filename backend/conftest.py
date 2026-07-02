import time
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(autouse=True)
def _fast_retries(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda _: None)


@pytest.fixture
def client():
    return TestClient(app)
