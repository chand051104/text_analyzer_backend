import pytest
from fastapi import status
from app.schemas.user import UserCreate


def test_register_user(client):
    """Test user registration."""
    user_data = {
        "username": "newuser",
        "email": "newuser@example.com", 
        "password": "newpassword123"
    }
    
    response = client.post("/auth/register", json=user_data)
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert data["is_active"] is True
    assert "id" in data


def test_register_duplicate_username(client, test_user):
    """Test registration with duplicate username."""
    user_data = {
        "username": test_user.username,
        "email": "different@example.com",
        "password": "password123"
    }
    
    response = client.post("/auth/register", json=user_data)
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Username already registered" in response.json()["detail"]


def test_login_success(client, test_user):
    """Test successful login."""
    login_data = {
        "username": test_user.username,
        "password": "testpassword"
    }
    
    response = client.post("/auth/login", data=login_data)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials(client, test_user):
    """Test login with invalid credentials."""
    login_data = {
        "username": test_user.username,
        "password": "wrongpassword"
    }
    
    response = client.post("/auth/login", data=login_data)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Incorrect username or password" in response.json()["detail"]
