import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "后端服务运行正常"


def test_chat_empty_question():
    resp = client.get("/api/chat?question=   &session_id=test")
    assert resp.status_code == 200
    assert "不可为空" in resp.json()["answer"]


def test_chat_too_long():
    long_q = "农" * 400
    resp = client.get(f"/api/chat?question={long_q}&session_id=test")
    assert resp.status_code == 200
    assert "过长" in resp.json()["answer"]


def test_clear_session():
    resp = client.post("/api/chat-clear-session?session_id=test")
    assert resp.status_code == 200
    assert resp.json()["code"] == 200


def test_file_list_empty():
    resp = client.get("/api/file-list")
    assert resp.status_code == 200
    assert isinstance(resp.json()["data"], list)