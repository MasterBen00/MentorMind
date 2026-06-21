from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.models import *  # noqa: F403
from app.db.session import get_db
from app.main import create_app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient) -> str:
    response = client.post("/api/v1/auth/magic-link", json={"email": "learner@example.com"})
    assert response.status_code == 200
    dev_link = response.json()["dev_magic_link"]
    token = dev_link.split("token=")[1]
    verify = client.post("/api/v1/auth/verify", json={"token": token})
    assert verify.status_code == 200
    return verify.json()["access_token"]


def test_magic_link_login_and_topic_creation(client: TestClient) -> None:
    access_token = login(client)
    response = client.post(
        "/api/v1/topics",
        json={"title": "Kafka", "goal": "Learn Kafka in 2 weeks", "target_deadline_days": 14},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Kafka"
    assert [node["title"] for node in data["nodes"]][:3] == ["Basics", "Topics", "Producers"]
    node_id = data["nodes"][0]["id"]
    progress = client.patch(
        f"/api/v1/topics/{data['id']}/nodes/{node_id}",
        json={"status": "completed", "mastery_level": 0.9},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert progress.status_code == 200
    assert progress.json()["status"] == "completed"


def test_learning_workflow_generation(client: TestClient) -> None:
    access_token = login(client)
    headers = {"Authorization": f"Bearer {access_token}"}
    topic_response = client.post("/api/v1/topics", json={"title": "Kafka"}, headers=headers)
    topic_id = topic_response.json()["id"]

    lesson = client.post(
        f"/api/v1/topics/{topic_id}/lessons/generate",
        json={"concept": "Partitions", "visual_mode": True},
        headers=headers,
    )
    assert lesson.status_code == 200
    assert "Partitions" in lesson.json()["title"]
    assert "flowchart" in lesson.json()["diagram_mermaid"]

    resources = client.get(f"/api/v1/topics/{topic_id}/resources", headers=headers)
    assert resources.status_code == 200
    assert resources.json()[0]["quality_rank"] == 1

    quiz = client.get(f"/api/v1/topics/{topic_id}/quizzes/generate", headers=headers)
    assert quiz.status_code == 200
    first_question = quiz.json()["questions"][0]
    attempt = client.post(
        f"/api/v1/topics/{topic_id}/quizzes/attempts",
        json={"answers": [{"question_id": first_question["id"], "answer": first_question["answer"]}]},
        headers=headers,
    )
    assert attempt.status_code == 200
    assert attempt.json()["score"] == 100

    cards = client.post(f"/api/v1/topics/{topic_id}/flashcards/generate", json={"count": 3}, headers=headers)
    assert cards.status_code == 200
    assert len(cards.json()) == 3

    plan = client.post(f"/api/v1/topics/{topic_id}/study-plans", json={"duration_days": 14}, headers=headers)
    assert plan.status_code == 200
    assert plan.json()["title"] == "Kafka in 14 days"

    doc = client.post(
        "/api/v1/rag/documents",
        json={"filename": "notes.txt", "content_type": "text/plain", "text": "Kafka partitions distribute topic data."},
        headers=headers,
    )
    assert doc.status_code == 200
    upload = client.post(
        "/api/v1/rag/upload",
        files={"file": ("notes.md", b"Kafka consumers read partitions.", "text/markdown")},
        headers=headers,
    )
    assert upload.status_code == 200
    search = client.post("/api/v1/rag/search", json={"query": "partitions"}, headers=headers)
    assert search.status_code == 200
    assert "partitions" in search.json()[0]["content"]

    tutor = client.post(
        "/api/v1/tutor/chat",
        json={"topic_id": topic_id, "message": "Explain partitions", "visual_mode": True},
        headers=headers,
    )
    assert tutor.status_code == 200
    assert "Kafka" in tutor.json()["answer"]
    assert "flowchart" in tutor.json()["diagram_mermaid"]

    memory = client.get("/api/v1/memory/summary", headers=headers)
    assert memory.status_code == 200
    assert memory.json()["recent_activity"]

    workflow = client.post(
        "/api/v1/ai/learning-workflow",
        json={"topic": "Kafka", "learner_context": "Weak on partitions", "mode": "assessment"},
        headers=headers,
    )
    assert workflow.status_code == 200
    assert workflow.json()["run_id"]
    assert workflow.json()["topic"] == "Kafka"
    assert "partitions" in workflow.json()["progress"]

    completion = client.post(
        "/api/v1/ai/complete",
        json={"system": "You are MentorMind", "prompt": "Explain Kafka"},
        headers=headers,
    )
    assert completion.status_code == 200
    assert "Explain Kafka" in completion.json()["response"] or completion.json()["response"]

    providers = client.get("/api/v1/providers/search?query=Kafka", headers=headers)
    assert providers.status_code == 200
    assert {item["provider"] for item in providers.json()} >= {"YouTube", "GitHub", "Google Books"}

    metrics = client.get("/api/v1/metrics")
    assert metrics.status_code == 200
    assert metrics.json()["request_count"] >= 1

    validation = client.get("/api/v1/integrations/validate", headers=headers)
    assert validation.status_code == 200
    assert "database" in validation.json()

    job = client.post(
        "/api/v1/rag/upload/jobs",
        files={"file": ("job-note.md", b"Kafka brokers store topic partitions.", "text/markdown")},
        headers=headers,
    )
    assert job.status_code == 200
    job_status = client.get(f"/api/v1/jobs/{job.json()['id']}", headers=headers)
    assert job_status.status_code == 200
    assert job_status.json()["status"] in {"queued", "completed"}


def test_dashboard_requires_auth(client: TestClient) -> None:
    response = client.get("/api/v1/dashboard")
    assert response.status_code == 401
