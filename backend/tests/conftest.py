import os
import tempfile
from pathlib import Path

# Must be set before the app is imported so tests never touch the development database.
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(tempfile.mkdtemp()) / 'test.db').as_posix()}"
# Overrides any real key in backend/.env so tests can never spend Sarvam credits.
os.environ["SARVAM_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def student(client):
    """Headers for a fresh, isolated demo student."""
    response = client.post("/api/v1/onboarding", json={"demo": True})
    assert response.status_code == 201, response.text
    return {"Authorization": f"Bearer {response.json()['token']}"}
