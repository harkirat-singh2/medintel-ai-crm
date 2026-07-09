import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


@pytest.fixture
async def auth_setup(client: AsyncClient) -> tuple[dict, str]:
    # 1. Register and Login User
    username = "interaction_tester"
    password = "password123"
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": "int_tester@clinic.com",
            "password": password,
        },
    )
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create an HCP to log interaction against
    hcp_response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. Stephen Strange",
            "specialty": "Neurosurgery",
            "email": "strange@sanctum.com",
            "phone": "+19999999",
            "hospital": "Metro General Hospital",
        },
        headers=headers,
    )
    hcp_id = hcp_response.json()["id"]

    return headers, hcp_id


async def test_log_and_get_interaction(client: AsyncClient, auth_setup: tuple[dict, str]):
    headers, hcp_id = auth_setup

    interaction_payload = {
        "hcp_id": hcp_id,
        "date": "2026-07-09",
        "time": "14:30:00",
        "sentiment": "Positive",
        "products_discussed": ["NeuroShield", "SpineRestore"],
        "topics_discussed": ["Post-op recovery study", "Dosing guidelines"],
        "samples_distributed": [
            {"product": "NeuroShield 10mg", "quantity": 5}
        ],
        "materials_shared": [
            {"name": "NeuroShield Brochure v2", "url": "https://medintel.ai/assets/pdf"}
        ],
        "outcomes": "HCP requested follow up on study results.",
        "notes": "HCP was very engaged in spinal recovery topics.",
        "follow_ups": [
            {"task": "Send latest Neurosurgery study PDF", "due_date": "2026-07-15"}
        ]
    }

    # Log interaction
    response = await client.post(
        "/api/v1/interactions/",
        json=interaction_payload,
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["sentiment"] == "Positive"
    assert "id" in data
    
    # Verify products and topics lists were mapped correctly
    products = [p["product"] for p in data["products"]]
    assert "NeuroShield" in products
    assert "SpineRestore" in products

    topics = [t["topic"] for t in data["topics"]]
    assert "Post-op recovery study" in topics

    follow_ups = data["follow_ups"]
    assert len(follow_ups) == 1
    assert follow_ups[0]["task"] == "Send latest Neurosurgery study PDF"

    # Get interaction list
    list_response = await client.get("/api/v1/interactions/", headers=headers)
    assert list_response.status_code == 200
    list_data = list_response.json()
    assert list_data["total"] >= 1
