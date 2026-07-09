import pytest
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError

from app.repositories.hcp_repository import HCPRepository

pytestmark = pytest.mark.asyncio


@pytest.fixture
async def auth_headers(client: AsyncClient) -> dict:
    username = "hcp_tester"
    password = "password123"
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": "hcp_tester@clinic.com",
            "password": password,
        },
    )
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def test_create_and_get_hcp(client: AsyncClient, auth_headers: dict):
    # Create HCP
    hcp_data = {
        "name": "Dr. Sarah Connor",
        "specialty": "Cardiology",
        "email": "sarah@connorcardio.com",
        "phone": "+1234567890",
        "hospital": "Central Cardiology Clinic",
    }
    response = await client.post(
        "/api/v1/hcps/",
        json=hcp_data,
        headers=auth_headers,
    )
    assert response.status_code == 201
    created_hcp = response.json()
    assert created_hcp["name"] == "Dr. Sarah Connor"
    assert created_hcp["specialty"] == "Cardiology"
    assert "id" in created_hcp

    # Get HCP details
    get_response = await client.get(
        f"/api/v1/hcps/{created_hcp['id']}",
        headers=auth_headers,
    )
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Dr. Sarah Connor"


async def test_list_and_search_hcps(client: AsyncClient, auth_headers: dict):
    # Add an HCP
    await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. Bruce Banner",
            "specialty": "Oncology",
            "email": "hulk@gammahealth.com",
            "phone": "+11223344",
            "hospital": "Gamma Research Labs",
        },
        headers=auth_headers,
    )

    # Search for Bruce
    response = await client.get(
        "/api/v1/hcps/?search=Bruce",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    names = [item["name"] for item in data["items"]]
    assert "Dr. Bruce Banner" in names


async def test_create_hcp_without_email(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. No Email",
            "specialty": "Dermatology",
            "phone": "+15550001",
            "hospital": "General Hospital",
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Dr. No Email"
    assert data["email"] is None
    assert data["phone"] == "+15550001"


async def test_create_hcp_without_phone(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. No Phone",
            "specialty": "Neurology",
            "email": "nophone@clinic.com",
            "hospital": "Neuro Center",
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Dr. No Phone"
    assert data["email"] == "nophone@clinic.com"
    assert data["phone"] is None


async def test_create_hcp_with_required_fields_only(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. Required Only",
            "specialty": "Oncology",
            "hospital": "Oncology Center",
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Dr. Required Only"
    assert data["email"] is None
    assert data["phone"] is None


async def test_create_hcp_rolls_back_on_db_failure(client: AsyncClient, auth_headers: dict, monkeypatch):
    original_create = HCPRepository.create
    call_count = {"count": 0}

    async def flaky_create(self, obj_in):
        if call_count["count"] == 0:
            call_count["count"] += 1
            raise IntegrityError("insert", {}, Exception("boom"))
        return await original_create(self, obj_in)

    monkeypatch.setattr(HCPRepository, "create", flaky_create)

    failure_response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. Rollback",
            "specialty": "Internal Medicine",
            "hospital": "Rollback Hospital",
        },
        headers=auth_headers,
    )
    assert failure_response.status_code == 400
    assert "database constraint" in failure_response.json()["detail"].lower()

    success_response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. After Rollback",
            "specialty": "Internal Medicine",
            "hospital": "Rollback Hospital",
        },
        headers=auth_headers,
    )
    assert success_response.status_code == 201
    assert success_response.json()["email"] is None
