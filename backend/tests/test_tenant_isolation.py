import uuid

import pytest
from httpx import AsyncClient
from langchain_core.messages import AIMessage

from app.services import chat_service as chat_service_module

pytestmark = pytest.mark.asyncio


async def register_and_login(client: AsyncClient, username: str, email: str) -> dict:
    password = "password123"
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password,
        },
    )
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def create_hcp(client: AsyncClient, headers: dict, name: str, email: str):
    response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": name,
            "specialty": "Cardiology",
            "email": email,
            "phone": "+15550001",
            "hospital": "Central Hospital",
        },
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


async def test_tenant_isolation_blocks_cross_user_access(client: AsyncClient):
    user1_headers = await register_and_login(client, "tenant_one", "tenant_one@clinic.com")
    user2_headers = await register_and_login(client, "tenant_two", "tenant_two@clinic.com")

    shared_email = "shared-doctor@clinic.com"
    user1_hcp = await create_hcp(client, user1_headers, "Dr. Alice Tenant", shared_email)
    user2_hcp = await create_hcp(client, user2_headers, "Dr. Bob Tenant", shared_email)

    user1_interaction = await client.post(
        "/api/v1/interactions/",
        json={
            "hcp_id": user1_hcp["id"],
            "date": "2026-07-09",
            "time": "09:30:00",
            "sentiment": "Positive",
            "notes": "Discussed product launch",
            "outcomes": "Follow up next week",
            "products_discussed": ["Product A"],
            "topics_discussed": ["efficacy"],
            "samples_distributed": [],
            "materials_shared": [],
            "follow_ups": [],
        },
        headers=user1_headers,
    )
    assert user1_interaction.status_code == 201
    interaction_id = user1_interaction.json()["id"]

    list_response = await client.get("/api/v1/hcps/", headers=user2_headers)
    assert list_response.status_code == 200
    list_data = list_response.json()
    assert list_data["total"] == 1
    assert [item["name"] for item in list_data["items"]] == ["Dr. Bob Tenant"]

    search_response = await client.get("/api/v1/hcps/?search=Alice", headers=user2_headers)
    assert search_response.status_code == 200
    assert search_response.json()["total"] == 0

    direct_hcp_response = await client.get(f"/api/v1/hcps/{user1_hcp['id']}", headers=user2_headers)
    assert direct_hcp_response.status_code == 404

    direct_interaction_response = await client.get(
        f"/api/v1/interactions/{interaction_id}",
        headers=user2_headers,
    )
    assert direct_interaction_response.status_code == 404

    forbidden_interaction_response = await client.post(
        "/api/v1/interactions/",
        json={
            "hcp_id": user1_hcp["id"],
            "date": "2026-07-09",
            "time": "09:30:00",
            "sentiment": "Neutral",
            "products_discussed": [],
            "topics_discussed": [],
            "samples_distributed": [],
            "materials_shared": [],
            "follow_ups": [],
        },
        headers=user2_headers,
    )
    assert forbidden_interaction_response.status_code == 404


async def test_chat_sessions_are_scoped_by_user(db_session, monkeypatch):
    chat_service_module.session_store.clear()

    class FakeAgent:
        async def ainvoke(self, state, config):
            state["messages"].append(AIMessage(content=f"reply:{state.get('user_id')}"))
            return state

    monkeypatch.setattr(chat_service_module, "agent_app", FakeAgent())

    service = chat_service_module.ChatService(db_session)
    user1_id = uuid.uuid4()
    user2_id = uuid.uuid4()
    shared_session_id = "shared-session-id"

    first_response = await service.process_chat_message(user1_id, "hello", shared_session_id)
    second_response = await service.process_chat_message(user2_id, "hello", shared_session_id)

    assert first_response["reply"] == f"reply:{user1_id}"
    assert second_response["reply"] == f"reply:{user2_id}"
    assert set(chat_service_module.session_store.keys()) == {str(user1_id), str(user2_id)}
    assert shared_session_id in chat_service_module.session_store[str(user1_id)]
    assert shared_session_id in chat_service_module.session_store[str(user2_id)]
    assert chat_service_module.session_store[str(user1_id)][shared_session_id]["messages"][-1].content == f"reply:{user1_id}"
    assert chat_service_module.session_store[str(user2_id)][shared_session_id]["messages"][-1].content == f"reply:{user2_id}"
