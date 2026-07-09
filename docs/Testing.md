# MedIntel AI CRM - Testing Strategy

This document details the layout, execution, and validation practices for automated tests.

## Test Directory Structure

```text
backend/tests/
├── conftest.py          # Pytest fixtures, test database setup, overrides
├── api/                 # Endpoint tests (Client requests)
│   ├── test_auth.py
│   ├── test_hcps.py
│   └── test_interactions.py
├── services/            # Service layer tests (business logic)
│   └── test_interaction_service.py
└── langgraph/           # Mocked agent logic tests
    └── test_graph_flow.py
```

## Running Tests

To run the complete test suite locally:

1. Active the virtual environment:
   ```bash
   .venv\Scripts\activate
   ```
2. Execute `pytest`:
   ```bash
   pytest -v
   ```

## Test Database Isolation

All database testing overrides SQLAlchemy engines to point to an in-memory SQLite database (`sqlite+aiosqlite://`) or a separate postgres test schema, ensuring that development/production databases are never polluted by tests.
```python
# Sample override inside conftest.py
@pytest.fixture
async def db_session():
    # Setup test DB connection
    ...
```
