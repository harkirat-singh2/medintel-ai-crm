# MedIntel AI CRM - API Documentation

The MedIntel AI CRM backend serves a REST API at prefix `/api/v1` and provides interactive OpenAPI docs at `/docs`.

---

## 1. Authentication Endpoints

### `POST /api/v1/auth/register`
Creates a new user.
- **Request Body**:
  ```json
  {
    "username": "rep_jane",
    "email": "jane@medintel.ai",
    "password": "secure_password"
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "id": "uuid",
    "username": "rep_jane",
    "email": "jane@medintel.ai"
  }
  ```

### `POST /api/v1/auth/token`
Generates a JWT Access Token.
- **Request Body (OAuth2 Password Form)**:
  - `username`: "rep_jane"
  - `password`: "secure_password"
- **Response (200 OK)**:
  ```json
  {
    "access_token": "jwt_token_string",
    "token_type": "bearer"
  }
  ```

---

## 2. HCP Endpoints

### `GET /api/v1/hcps`
Lists HCPs with pagination, filtering, and search.
- **Query Params**:
  - `search`: Search name/specialty/hospital (optional)
  - `specialty`: Filter by specialty (optional)
  - `skip`: Pagination offset (default 0)
  - `limit`: Pagination limit (default 10)
- **Response (200 OK)**:
  ```json
  {
    "total": 45,
    "items": [
      {
        "id": "uuid",
        "name": "Dr. Sarah Connor",
        "specialty": "Cardiology",
        "email": "sarah.connor@hospital.com",
        "phone": "+123456789",
        "hospital": "City Hospital"
      }
    ]
  }
  ```

---

## 3. Interaction Endpoints

### `POST /api/v1/interactions`
Logs an interaction manually.
- **Request Body**:
  ```json
  {
    "hcp_id": "uuid",
    "date": "2026-07-09",
    "time": "14:30:00",
    "products_discussed": ["CardioShield"],
    "topics_discussed": ["Dosing Guidelines", "Clinical Efficacy"],
    "sentiment": "Positive",
    "samples_distributed": [{"product": "CardioShield 5mg", "quantity": 10}],
    "materials_shared": [{"name": "Efficacy Study PDF", "url": "https://..."}],
    "outcomes": "HCP agreed to prescribe CardioShield to next 5 qualifying patients.",
    "notes": "HCP was very responsive.",
    "follow_up_task": "Email the clinical trials overview",
    "follow_up_due_date": "2026-07-12"
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "id": "uuid",
    "user_id": "uuid",
    "hcp_id": "uuid",
    "date": "2026-07-09",
    "time": "14:30:00",
    "products_discussed": ["CardioShield"],
    "topics_discussed": ["Dosing Guidelines", "Clinical Efficacy"],
    "sentiment": "Positive",
    "outcomes": "HCP agreed to prescribe...",
    "notes": "HCP was very responsive."
  }
  ```

---

## 4. Chat/AI Agent Endpoints

### `POST /api/v1/chat/message`
Sends a message to the LangGraph AI Assistant.
- **Request Body**:
  ```json
  {
    "message": "I just met Dr. Sarah Connor. We discussed CardioShield dosing. Sentiment was very positive, and she asked for the trial PDF.",
    "session_id": "optional-uuid-for-continuing-chat"
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "session_id": "uuid",
    "reply": "I've detected you met with Dr. Sarah Connor. We've extracted CardioShield as the product and clinical trials as the topic. Could you confirm the date and time of the interaction?",
    "extracted_data": {
      "hcp_name": "Dr. Sarah Connor",
      "hcp_id": "uuid-if-found",
      "products_discussed": ["CardioShield"],
      "topics_discussed": ["Clinical trials"],
      "sentiment": "Positive",
      "materials_shared": [{"name": "trial PDF"}]
    },
    "missing_fields": ["date", "time", "outcomes"]
  }
  ```
