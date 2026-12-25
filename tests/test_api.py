import pytest
from unittest.mock import Mock
from fastapi.testclient import TestClient

import api


SAMPLE_TICKET = {
    "text": "The password reset link has expired.",
    "metadata": {
        "id": "TKT-001",
        "resolution": "Request a new password reset email."
    }
}


@pytest.fixture
def client(monkeypatch):

    monkeypatch.setattr(
        api,
        "SentenceTransformer",
        lambda name: object()
    )

    monkeypatch.setattr(
        api,
        "load_documents",
        lambda: [SAMPLE_TICKET]
    )

    monkeypatch.setattr(
        api,
        "create_embeddings",
        lambda model, documents: []
    )

    monkeypatch.setattr(
        api,
        "retrieve_ticket",
        lambda *args: (SAMPLE_TICKET, 0.85)
    )

    monkeypatch.setattr(
        api,
        "create_client",
        lambda: object()
    )

    monkeypatch.setattr(
        api,
        "generate_answer",
        lambda *args: "Request a new password reset email."
    )

    with TestClient(api.app) as test_client:
        yield test_client


def test_health_check(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_tickets(client):

    response = client.get("/tickets")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert response.json()[0]["metadata"]["id"] == "TKT-001"


def test_relevant_query(client):

    response = client.post(
        "/ask",
        json={"query": "My password reset link has expired."}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["found"] is True
    assert data["source"] == "TKT-001"
    assert data["answer"] == "Request a new password reset email."


def test_irrelevant_query(client, monkeypatch):

    monkeypatch.setattr(
        api,
        "retrieve_ticket",
        lambda *args: (None, 0.1)
    )

    mock_client = Mock()

    monkeypatch.setattr(api, "create_client", mock_client)

    response = client.post(
        "/ask",
        json={"query": "How can I cook pasta?"}
    )

    data = response.json()

    assert response.status_code == 200
    assert data["found"] is False
    assert data["source"] is None

    mock_client.assert_not_called()


@pytest.mark.parametrize("query", ["", "   "])
def test_empty_query(client, query):

    response = client.post(
        "/ask",
        json={"query": query}
    )

    assert response.status_code == 422


def test_gemini_failure(client, monkeypatch):

    mock_generator = Mock(
        side_effect=RuntimeError("API unavailable")
    )

    monkeypatch.setattr(
        api,
        "generate_answer",
        mock_generator
    )

    response = client.post(
        "/ask",
        json={"query": "My password reset link has expired."}
    )

    assert response.status_code == 502