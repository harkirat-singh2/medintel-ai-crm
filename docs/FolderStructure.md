# MedIntel AI CRM - Folder Structure

Below is the directory mapping for the enterprise application.

```text
medintel-ai-crm/
│
├── backend/
│   ├── app/
│   │   ├── api/               # API routes/endpoints (FastAPI Routers)
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── hcps.py
│   │   │   └── interactions.py
│   │   │
│   │   ├── core/              # Config, security, and log settings
│   │   │   ├── config.py
│   │   │   ├── constants.py
│   │   │   └── security.py
│   │   │
│   │   ├── database/          # Session maker, declarative bases
│   │   │   ├── base.py
│   │   │   ├── database.py
│   │   │   └── session.py
│   │   │
│   │   ├── models/            # SQLAlchemy database models
│   │   │   ├── hcp.py
│   │   │   ├── interaction.py
│   │   │   └── user.py
│   │   │
│   │   ├── repositories/      # Repository layer pattern
│   │   │   ├── base.py
│   │   │   ├── hcp_repository.py
│   │   │   ├── interaction_repository.py
│   │   │   └── user_repository.py
│   │   │
│   │   ├── services/          # Business logic service layer
│   │   │   ├── auth_service.py
│   │   │   ├── chat_service.py
│   │   │   ├── hcp_service.py
│   │   │   └── interaction_service.py
│   │   │
│   │   ├── schemas/           # Pydantic schemas for request/response validation
│   │   │   ├── auth.py
│   │   │   ├── hcp.py
│   │   │   └── interaction.py
│   │   │
│   │   ├── langgraph/         # LangGraph state machine config
│   │   │   ├── graph.py
│   │   │   ├── state.py
│   │   │   ├── nodes.py
│   │   │   └── tools.py
│   │   │
│   │   └── main.py            # Application entrypoint
│   │
│   ├── tests/                 # Unit, integration, and api tests
│   ├── pyproject.toml         # Dependencies and Python settings
│   └── Dockerfile             # Production Docker build configuration
│
└── frontend/                  # React dashboard
    ├── src/
    │   ├── components/        # Reusable visual components
    │   ├── features/          # Redux features (chatSlice, authSlice)
    │   ├── hooks/             # Custom hooks (React Query)
    │   ├── pages/             # Layout pages (Dashboard, InteractionLog)
    │   ├── store/             # Redux central store config
    │   ├── App.tsx
    │   └── main.tsx
    ├── tailwind.config.js
    └── package.json
```
