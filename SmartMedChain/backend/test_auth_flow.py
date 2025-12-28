import pytest
from fastapi.testclient import TestClient
from app import app
import models, database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Use a separate test database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

models.Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[database.get_db] = override_get_db

client = TestClient(app)

def test_register_and_login():
    # Register
    response = client.post(
        "/api/auth/register",
        json={"username": "testuser", "password": "password123", "email": "test@example.com"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

    # Login
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "password123"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    assert token is not None
    return token

def test_chat_history_recording():
    # Login first
    login_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "password123"}
    )
    if login_response.status_code != 200:
        # Register if not exists (re-run scenario)
        client.post(
            "/api/auth/register",
            json={"username": "testuser", "password": "password123", "email": "test@example.com"}
        )
        login_response = client.post(
            "/api/auth/login",
            data={"username": "testuser", "password": "password123"}
        )
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Chat
    response = client.post(
        "/api/chat",
        json={"question": "What is hypertension?"},
        headers=headers
    )
    if response.status_code != 200:
        print(f"Chat API failed: {response.json()}")
    assert response.status_code == 200
    
    # Check History
    history_response = client.get("/api/chat/history", headers=headers)
    assert history_response.status_code == 200
    history = history_response.json()
    assert len(history) >= 2 # One user msg, one AI msg
    assert history[-2]["message"] == "What is hypertension?"
    assert history[-2]["sender"] == "user"
    assert history[-1]["sender"] == "ai"

def test_get_profile():
    token_response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "password123"}
    )
    token = token_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

if __name__ == "__main__":
    try:
        test_register_and_login()
        test_get_profile()
        test_chat_history_recording()
        print("✅ All auth and chat history tests passed!")
    except Exception as e:
        print(f"❌ Tests failed: {e}")
        import traceback
        traceback.print_exc()
