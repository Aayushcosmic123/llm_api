
from fastapi.testclient import TestClient

from src.main import app

from src.core.dependencies import get_provider

from tests.mock_provider import MockProvider


def get_mock_provider():

    provider = MockProvider()

    try:

        yield provider

    finally:

        provider.close()


def test_chat_success():

    app.dependency_overrides[
        get_provider
    ] = get_mock_provider

    try:

        with TestClient(app) as client:

            response = client.post(
                "/chat",
                json={
                    "prompt": "Explain Python generators."
                }
            )

            assert response.status_code == 200

            data = response.json()

            assert data["answer"] == (
                "This is a mock LLM response."
            )

            assert data["provider"] == "mock"

            assert data["model"] == "mock-model"

            assert data["usage"]["total_tokens"] == 30

    finally:

        app.dependency_overrides.pop(
            get_provider,
            None
        )
