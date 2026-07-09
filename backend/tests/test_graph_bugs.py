import pytest
from pydantic import BaseModel
from httpx import AsyncClient
from unittest.mock import AsyncMock, MagicMock

from app.langgraph.graph import is_confirmation_message
from app.langgraph.nodes import ExtractedInteraction, IntentClassification, SampleItem, normalize_hcp_name


def test_is_confirmation_message():
    assert is_confirmation_message("yes") is True
    assert is_confirmation_message("Yes please.") is True
    assert is_confirmation_message("confirm") is True
    assert is_confirmation_message("save") is True
    assert is_confirmation_message("go ahead") is True
    assert is_confirmation_message("log it") is True
    assert is_confirmation_message("done") is True
    assert is_confirmation_message("not yet") is False
    assert is_confirmation_message("hello") is False


def test_normalize_hcp_name():
    assert normalize_hcp_name("Dr. Sarah Connor") == "Sarah Connor"
    assert normalize_hcp_name("Dr Sarah Connor") == "Sarah Connor"
    assert normalize_hcp_name("doctor Sarah Connor") == "Sarah Connor"
    assert normalize_hcp_name("Sarah Connor") == "Sarah Connor"
    assert normalize_hcp_name("Mr. John") == "John"


@pytest.fixture
async def setup_test_data(client: AsyncClient) -> tuple[dict, str]:
    username = "bug_tester"
    password = "password123"
    await client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": "bug_tester@clinic.com",
            "password": password,
        },
    )
    login_response = await client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers, username


@pytest.mark.asyncio
async def test_doctor_lookup_normalized_match(client: AsyncClient, setup_test_data, monkeypatch):
    headers, _ = setup_test_data

    await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Sarah Connor",
            "specialty": "Cardiology",
            "email": "sarah.connor1@apollo.com",
            "hospital": "Apollo Hospital",
        },
        headers=headers,
    )

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. Sarah Connor",
        date="2026-07-09",
        time="10:30:00",
        products_discussed=["CardioShield"],
        sentiment="Positive",
    )
    mock_structured_llm.ainvoke = AsyncMock(side_effect=[mock_intent_output, mock_extraction_output])
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)
    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    response = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. Sarah Connor today"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()

    assert data["extracted_data"]["hcp_name"] == "Dr. Sarah Connor"
    assert data["extracted_data"]["hcp_id"] is not None
    assert "hcp_name" not in data["validation_errors"]
    assert "hcp_not_found" not in data["validation_errors"]


@pytest.mark.asyncio
async def test_doctor_not_found_validation_error(client: AsyncClient, setup_test_data, monkeypatch):
    headers, _ = setup_test_data

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. John Watson",
        date="2026-07-09",
    )
    mock_structured_llm.ainvoke = AsyncMock(side_effect=[mock_intent_output, mock_extraction_output])
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)
    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    response = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. John Watson today"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()

    assert "hcp_not_found" in data["validation_errors"]
    assert "hcp_name" not in data["validation_errors"]
    assert "no hcp matching" in data["validation_errors"]["hcp_not_found"].lower()


@pytest.mark.asyncio
async def test_multiple_doctors_match(client: AsyncClient, setup_test_data, monkeypatch):
    headers, _ = setup_test_data

    await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Sarah Connor",
            "specialty": "Cardiology",
            "email": "sarah.multi1@apollo.com",
            "hospital": "Apollo Hospital",
        },
        headers=headers,
    )
    await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Sarah Connor",
            "specialty": "Pediatrics",
            "email": "sarah.multi2@general.com",
            "hospital": "City General Hospital",
        },
        headers=headers,
    )

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. Sarah Connor",
        date="2026-07-09",
    )
    mock_structured_llm.ainvoke = AsyncMock(side_effect=[mock_intent_output, mock_extraction_output])
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)

    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    response = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. Sarah Connor today"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()

    assert "hcp_not_found" in data["validation_errors"]
    assert "multiple doctors match" in data["validation_errors"]["hcp_not_found"].lower()


@pytest.mark.asyncio
async def test_confirmation_flow_saves_without_reextraction(client: AsyncClient, setup_test_data, monkeypatch):
    headers, _ = setup_test_data

    await client.post(
        "/api/v1/hcps/",
        json={
            "name": "Sarah Confirm",
            "specialty": "Cardiology",
            "email": "sarah.confirm@apollo.com",
            "hospital": "Apollo Hospital",
        },
        headers=headers,
    )

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. Sarah Confirm",
        date="2026-07-09",
        sentiment="Positive",
        notes="Discussed CardioShield",
    )
    mock_structured_llm.ainvoke = AsyncMock(side_effect=[mock_intent_output, mock_extraction_output])
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)
    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    response1 = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. Sarah Confirm today, positive notes"},
        headers=headers,
    )
    assert response1.status_code == 200
    data1 = response1.json()
    session_id = data1["session_id"]
    assert data1["extracted_data"]["hcp_name"] == "Dr. Sarah Confirm"
    assert data1["confirmed"] is False

    mock_intent_output_confirm = IntentClassification(intent="GENERAL_CHAT", confidence=0.95)
    mock_structured_llm.ainvoke = AsyncMock(return_value=mock_intent_output_confirm)

    response2 = await client.post(
        "/api/v1/chat/message",
        json={"message": "yes please", "session_id": session_id},
        headers=headers,
    )
    assert response2.status_code == 200
    data2 = response2.json()

    assert data2["confirmed"] is True
    assert data2["extracted_data"]["hcp_name"] == "Dr. Sarah Confirm"
    assert data2["refresh_dashboard"] is True
    assert data2["saved_interaction"]["hcp_name"] == "Dr. Sarah Confirm"
    assert len(data2["ai_insights"]) > 0
    assert "Logged Successfully!" in data2["reply"]


@pytest.mark.asyncio
async def test_conversational_doctor_registration_flow(client: AsyncClient, setup_test_data, monkeypatch):
    headers, _ = setup_test_data

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. Sarah Register",
        date="2026-07-09",
        sentiment="Positive",
        notes="Discussed CardioShield",
    )
    mock_intent_output_confirm = IntentClassification(intent="GENERAL_CHAT", confidence=0.95)
    mock_intent_output_collect = IntentClassification(intent="GENERAL_CHAT", confidence=0.95)

    class NewDoctorProfileMock(BaseModel):
        specialty: str | None
        hospital: str | None
        email: str | None
        phone: str | None

    mock_profile_res = NewDoctorProfileMock(
        specialty="Cardiology",
        hospital="Apollo Hospital",
        email="sarah.reg@apollo.com",
        phone="+12345",
    )

    mock_structured_llm.ainvoke = AsyncMock(side_effect=[
        mock_intent_output,
        mock_extraction_output,
        mock_intent_output_confirm,
        mock_intent_output_collect,
        mock_profile_res,
    ])
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)
    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    response1 = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. Sarah Register today, positive notes"},
        headers=headers,
    )
    assert response1.status_code == 200
    data1 = response1.json()
    session_id = data1["session_id"]

    assert data1["extracted_data"]["hcp_name"] == "Dr. Sarah Register"
    assert "hcp_not_found" in data1["validation_errors"]
    assert "register" in data1["reply"].lower()

    response2 = await client.post(
        "/api/v1/chat/message",
        json={"message": "yes", "session_id": session_id},
        headers=headers,
    )
    assert response2.status_code == 200
    data2 = response2.json()
    assert "specialty" in data2["reply"].lower()

    response3 = await client.post(
        "/api/v1/chat/message",
        json={"message": "She is a Cardiologist at Apollo Hospital", "session_id": session_id},
        headers=headers,
    )
    assert response3.status_code == 200
    data3 = response3.json()

    assert data3["confirmed"] is True
    assert "Logged Successfully!" in data3["reply"]
    assert data3["extracted_data"]["hcp_name"] == "Dr. Sarah Register"
    assert data3["extracted_data"]["hcp_id"] is not None
    assert data3["refresh_dashboard"] is True
    assert data3["saved_interaction"]["hcp_name"] == "Dr. Sarah Register"


@pytest.mark.asyncio
async def test_conversational_doctor_registration_without_contact_details_stores_nulls(client: AsyncClient, setup_test_data, monkeypatch):
    headers, _ = setup_test_data

    mock_llm = MagicMock()
    mock_structured_llm = MagicMock()
    mock_intent_output = IntentClassification(intent="LOG_INTERACTION", confidence=0.99)
    mock_extraction_output = ExtractedInteraction(
        hcp_name="Dr. Null Contact",
        date="2026-07-09",
        sentiment="Positive",
        notes="Discussed CardioShield",
    )
    mock_intent_output_confirm = IntentClassification(intent="GENERAL_CHAT", confidence=0.95)
    mock_intent_output_collect = IntentClassification(intent="GENERAL_CHAT", confidence=0.95)

    class NewDoctorProfileMock(BaseModel):
        specialty: str | None
        hospital: str | None
        email: str | None
        phone: str | None

    mock_profile_res = NewDoctorProfileMock(
        specialty="Cardiology",
        hospital="Apollo Hospital",
        email=None,
        phone=None,
    )

    mock_structured_llm.ainvoke = AsyncMock(side_effect=[
        mock_intent_output,
        mock_extraction_output,
        mock_intent_output_confirm,
        mock_intent_output_collect,
        mock_profile_res,
    ])
    mock_llm.with_structured_output = MagicMock(return_value=mock_structured_llm)
    monkeypatch.setattr("app.langgraph.nodes.get_llm", lambda *args, **kwargs: mock_llm)

    response1 = await client.post(
        "/api/v1/chat/message",
        json={"message": "I met with Dr. Null Contact today"},
        headers=headers,
    )
    assert response1.status_code == 200
    session_id = response1.json()["session_id"]

    response2 = await client.post(
        "/api/v1/chat/message",
        json={"message": "yes", "session_id": session_id},
        headers=headers,
    )
    assert response2.status_code == 200
    assert "specialty" in response2.json()["reply"].lower()

    response3 = await client.post(
        "/api/v1/chat/message",
        json={"message": "She is a Cardiologist at Apollo Hospital", "session_id": session_id},
        headers=headers,
    )
    assert response3.status_code == 200
    data3 = response3.json()
    assert data3["confirmed"] is True
    assert data3["refresh_dashboard"] is True
    assert data3["saved_interaction"]["hcp_name"] == "Dr. Null Contact"

    hcp_lookup = await client.get(
        "/api/v1/hcps/",
        params={"search": "Dr. Null Contact"},
        headers=headers,
    )
    assert hcp_lookup.status_code == 200
    hcp_data = hcp_lookup.json()
    assert hcp_data["total"] == 1
    assert hcp_data["items"][0]["email"] is None
    assert hcp_data["items"][0]["phone"] is None
