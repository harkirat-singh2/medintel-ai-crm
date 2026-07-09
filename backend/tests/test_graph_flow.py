import pytest
from unittest.mock import AsyncMock, MagicMock
from httpx import AsyncClient
from app.llm import groq
from app.langgraph.nodes import IntentClassification, ExtractedInteraction, SampleItem

pytestmark = pytest.mark.asyncio


@pytest.fixture
async def auth_and_hcp(client: AsyncClient) -> tuple[dict, str]:
    # 1. Register/Login user
    username = "graph_tester"
    password = "password123"
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": "graph_tester@clinic.com",
            "password": password,
        },
    )
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create HCP with unique name
    hcp_response = await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Dr. Sarah Flow",
            "specialty": "Cardiology",
            "email": "sarah.flow@clinic.com",
            "phone": "+12345",
            "hospital": "City Hospital",
        },
        headers=headers,
    )
    hcp_id = hcp_response.json()["id"]
    return headers, hcp_id


async def test_full_conversational_flow(client: AsyncClient, auth_and_hcp: tuple[dict, str], monkeypatch):
    headers, hcp_id = auth_and_hcp

    # Mock ChatGroq.with_structured_output and standard ainvoke
    mock_llm = MagicMock()
    
    # 1. Mock intent detection
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.95)
    
    # 2. Mock extraction
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. Sarah Flow",
        date="2026-07-09",
        time="14:30:00",
        products_discussed=["CardioShield"],
        topics_discussed=["dosing"],
        sentiment="Positive",
        samples_distributed=[SampleItem(product="CardioShield 5mg", quantity=5)],
        materials_shared=[],
        outcomes="Agreed to prescribe",
        notes="Doctor was receptive"
    )

    # 3. Mock summarization & recommendations response content
    mock_summary_response = MagicMock()
    mock_summary_response.content = "Dr. Sarah Flow discussed CardioShield dosing guidelines with positive clinical reception."
    
    mock_recommendation_response = MagicMock()
    mock_recommendation_response.content = '[{"task": "Send dosing sheet guidelines", "due_date": "2026-07-12"}]'

    # Set up mock behaviors
    mock_structured_llm = MagicMock()
    # Structured outputs return intent first, then extraction
    mock_structured_llm.ainvoke = AsyncMock(side_effect=[mock_intent_output, mock_extraction_output])
    
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)
    mock_llm.ainvoke = AsyncMock(side_effect=[mock_summary_response, mock_recommendation_response])

    # Apply monkeypatch to make get_llm return our mock
    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    # Message 1: Initial report
    response1 = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. Sarah Flow today to talk about CardioShield dosing."},
        headers=headers,
    )
    assert response1.status_code == 200
    data1 = response1.json()
    session_id = data1["session_id"]
    
    assert data1["extracted_data"]["hcp_name"] == "Dr. Sarah Flow"
    assert data1["extracted_data"]["hcp_id"] is not None
    assert data1["confirmed"] is False

    # Message 2: Send confirmation command "yes, please save it"
    # Mocking next intent to remain LOG_INTERACTION
    mock_intent_output_confirm = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    # Return empty extraction since they are just confirming
    mock_extraction_output_confirm = ExtractedInteraction()
    
    mock_structured_llm.ainvoke = AsyncMock(side_effect=[mock_intent_output_confirm, mock_extraction_output_confirm])

    response2 = await client.post(
        "/api/v1/chat/message",
        json={"message": "Yes, please log this interaction.", "session_id": session_id},
        headers=headers,
    )
    assert response2.status_code == 200
    data2 = response2.json()
    assert data2["confirmed"] is True
    assert "Successfully!" in data2["reply"]
    assert data2["refresh_dashboard"] is True
    assert data2["saved_interaction"] is not None
    assert data2["saved_interaction"]["hcp_name"] == "Dr. Sarah Flow"
    assert len(data2["ai_insights"]) > 0
