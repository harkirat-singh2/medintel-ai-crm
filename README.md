# 🏥 MedIntel AI CRM

<p align="center">
  <b>AI-Powered CRM for Healthcare Professionals</b><br>
  Built with <b>LangGraph</b>, <b>FastAPI</b>, <b>React</b>, <b>Redux Toolkit</b>, <b>PostgreSQL</b>, and <b>Groq Gemma2-9B-it</b>.
</p>

---

## 📌 Overview

MedIntel AI CRM is an enterprise-grade AI-powered Customer Relationship Management (CRM) platform designed for Pharmaceutical Sales Representatives.

Instead of manually filling lengthy CRM forms after every doctor visit, users can simply describe their interaction in natural language. An AI assistant powered by **LangGraph** extracts structured information, validates it, asks only for missing details, summarizes the interaction, and securely stores it in the CRM.

The platform also provides a traditional form-based workflow, advanced search, dashboard analytics, and interaction history.

---

# ✨ Features

## 🤖 AI Interaction Logging

- Natural language conversation with AI
- Intelligent entity extraction
- Multi-turn conversations
- Context-aware follow-up questions
- Automatic interaction summaries
- AI-generated follow-up recommendations

---

## 📋 Traditional CRM

- Manual interaction form
- Doctor profile management
- Product tracking
- Follow-up management
- Meeting history

---

## 📊 Dashboard

- Total interactions
- Today's meetings
- Monthly activity
- Top discussed products
- Sentiment analysis
- Pending follow-ups

---

## 🔍 Search

Search interactions naturally.

Examples:

- Show meetings with Dr. Sharma
- CardioPlus interactions
- Meetings this month
- Negative interactions
- Pending follow-ups

---

## 🔐 Authentication

- JWT Authentication
- Protected Routes
- User-specific data isolation
- Secure API authorization

---

## 🏗 Tech Stack

### Backend

- FastAPI
- Python 3.11+
- SQLAlchemy
- PostgreSQL
- Alembic
- Docker

### AI

- LangGraph
- LangChain
- Groq API
- Gemma2-9B-it

### Frontend

- React
- TypeScript
- Redux Toolkit
- React Query
- TailwindCSS
- Vite

---

# 🧠 LangGraph Workflow

```
User Message
      │
      ▼
Intent Detection
      │
      ▼
Entity Extraction
      │
      ▼
Entity Validation
      │
      ▼
Missing Information Detection
      │
      ▼
HCP Lookup
      │
      ▼
Interaction Summary
      │
      ▼
User Confirmation
      │
      ▼
Database Save
      │
      ▼
Follow-up Recommendation
```

---

# 🛠 AI Capabilities

The AI assistant can

- Extract doctor names
- Detect products discussed
- Identify meeting date and time
- Detect sentiment
- Capture objections
- Track promotional materials
- Track sample distribution
- Generate summaries
- Recommend follow-ups
- Validate missing information

---

# 📂 Project Structure

```
medintel-ai-crm/

├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── langgraph/
│   │   ├── prompts/
│   │   ├── schemas/
│   │   └── utils/
│   │
│   └── tests/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── lib/
│   │   ├── store/
│   │   └── types/
│
└── docs/
```

---

# 🗄 Database Design

Main entities

- Users
- HCPs
- Interactions
- Products Discussed
- Topics Discussed
- Follow-ups
- Samples Distributed
- Materials Shared

Every interaction belongs to an authenticated user, ensuring complete tenant isolation.

---

# 🚀 Installation

## Backend

```bash
cd backend

uv sync

alembic upgrade head

uvicorn app.main:app --reload
```

Backend runs at

```
http://localhost:8000
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend runs at

```
http://localhost:5173
```

---

# ⚙ Environment Variables

Backend `.env`

```env
DATABASE_URL=postgresql://...

SECRET_KEY=your_secret

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=60

GROQ_API_KEY=your_groq_api_key
```

---

# 📡 REST API

## Authentication

```
POST /auth/register

POST /auth/token

GET /auth/me
```

---

## HCP

```
GET /hcps

POST /hcps

GET /hcps/{id}

PUT /hcps/{id}

DELETE /hcps/{id}
```

---

## Interactions

```
POST /interactions

GET /interactions

GET /interactions/{id}

PUT /interactions/{id}

DELETE /interactions/{id}
```

---

## AI

```
POST /chat
```

---

# 🧪 Testing

The application includes tests for

- Unit Tests
- Repository Tests
- Service Tests
- API Tests
- Authentication Tests
- LangGraph Workflow Tests
- Database Tests
- Integration Tests

---

# 🔒 Security

- JWT Authentication
- Password hashing
- Protected API routes
- User data isolation
- SQLAlchemy ORM
- Input validation
- Pydantic schemas
- Transaction rollback
- Centralized error handling

---

## 🐳 Running with Docker

```bash
docker compose up --build
```

Backend

```
http://localhost:8000
```

Frontend

```
http://localhost:3000
```

API Docs

```
http://localhost:8000/docs
```

# 📈 Production Features

- Repository Pattern
- Service Layer
- Dependency Injection
- Clean Architecture
- Async APIs
- Logging
- Validation
- Database migrations
- Docker support

---

# 📚 Documentation

Detailed documentation is available inside the **docs** folder.

- Architecture
- API Documentation
- Database Design
- LangGraph Workflow
- Folder Structure
- Decision Log
- Progress Tracker
- Deployment Guide
- Testing Guide

---

# 🔮 Future Improvements

- Voice interaction logging
- OCR prescription analysis
- Calendar integration
- Email follow-ups
- Mobile application
- Multi-language support
- Offline mode
- Analytics dashboard enhancements

---

# 👨‍💻 Why LangGraph?

Instead of using a single LLM call, the application employs a **multi-node LangGraph workflow** where each node has a dedicated responsibility:

- Intent Detection
- Entity Extraction
- Validation
- Missing Information Detection
- HCP Lookup
- Interaction Summarization
- Confirmation
- Database Persistence
- Follow-up Recommendation

This modular architecture improves reliability, maintainability, and testability while providing a more natural conversational experience.

---

# 🎯 Project Goal

This project demonstrates how Large Language Models can be integrated into enterprise CRM systems to improve data capture, reduce manual effort, and enhance the productivity of pharmaceutical sales representatives through AI-assisted workflows.

---

# 👤 Author

**Harkirat Singh**

Backend Developer | GenAI Enthusiast | FastAPI | LangGraph | React | PostgreSQL

---

## ⭐ If you found this project interesting, consider giving it a star.