from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from memology.main import app

# client = TestClient(app)

def test_anon_auth():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json=dict(username="test"))
    assert response.status_code == 200
    assert "token" in response.json()
    assert "token" in response.cookies

def test_logpass_auth():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json=dict(username="test", password="testpass"))
    print(response.content)
    assert response.status_code == 200
    assert "token" in response.json()
    assert "token" in response.cookies


@pytest.mark.depends(on="test_logpass_auth")
def test_lobby_creation():
    with TestClient(app) as client:
        session = client.post("/api/auth/login", json=dict(username="test", password="testpass")).cookies
        response = client.post("/api/games/testgame", cookies=auth)
        assert response.json()['response'] == 1
        
        