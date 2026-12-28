import os
import tempfile
from pathlib import Path

# Must be set before the app is imported so tests never touch the development database.
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(tempfile.mkdtemp()) / 'test.db').as_posix()}"
# Overrides any real key in backend/.env so tests can never spend Sarvam credits.
os.environ["SARVAM_API_KEY"] = ""
os.environ["SARVAM_VOICE_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import delete  # noqa: E402

from app.core.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import ApiUsage  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def fresh_usage_ledger(client):
    """Each test starts with no recorded AI usage, so rate limits never leak between tests."""
    with SessionLocal() as db:
        db.execute(delete(ApiUsage))
        db.commit()


@pytest.fixture
def enrollment():
    return {"profile": {
        "nickname": "Test", "grade": 7, "language": "en-IN",
        "interests": ["cricket", "shopping", "science", "space"],
        "goals": ["practical-thinking", "everyday-science"],
    }}


@pytest.fixture
def student(client, enrollment):
    """Headers for a fresh, isolated test student."""
    response = client.post("/api/v1/onboarding", json=enrollment)
    assert response.status_code == 201, response.text
    return {"Authorization": f"Bearer {response.json()['token']}"}
