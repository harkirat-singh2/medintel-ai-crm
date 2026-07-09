import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_register_user(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "username": "dr_smith",
            "email": "smith@clinic.com",
            "password": "supersecurepassword123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "dr_smith"
    assert data["email"] == "smith@clinic.com"
    assert "id" in data


async def test_register_user_duplicate_username(client: AsyncClient):
    # First registration
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": "dup_user",
            "email": "dup1@clinic.com",
            "password": "password123",
        },
    )
    # Second registration with duplicate username
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "username": "dup_user",
            "email": "dup2@clinic.com",
            "password": "password123",
        },
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Username already registered"


async def test_login_and_get_me(client: AsyncClient):
    username = "login_test"
    password = "password123"
    
    # Register
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": "login@clinic.com",
            "password": password,
        },
    )
    
    # Login to get token
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    
    # Access profile using token
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_response = await client.get("/api/v1/auth/me", headers=headers)
    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["username"] == username
