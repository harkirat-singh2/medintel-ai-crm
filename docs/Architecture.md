# MedIntel AI CRM - Architecture

This document describes the high-level system architecture, component relations, database layout, and interaction flows.

## System Diagram

```mermaid
graph TD
    Client[React Web Client] <--> |HTTPS / JWT| API[FastAPI Server]
    API <--> |SQLAlchemy Async| DB[(PostgreSQL)]
    API <--> |LangGraph State Machine| Agent[LangGraph AI Agent]
    Agent <--> |LangChain Groq| Groq[Groq API: gemma2-9b-it]
```

## Component Layout

1. **Frontend (React)**:
   - **View Layer**: Components built using TailwindCSS, optimized for desktop and mobile.
   - **State Management**: Redux Toolkit for UI state and chat history.
   - **Data Fetching**: React Query for API query/mutation caching and automatic invalidation.
2. **Backend (FastAPI)**:
   - **API Layer**: Controller layer mapping endpoints and executing validation via Pydantic schemas.
   - **Service Layer**: Orchestrates business rules and coordinates between repositories and external integrations (LangGraph).
   - **Repository Layer**: Encapsulates DB queries using Async SQLAlchemy, keeping queries separated from business logic.
3. **LangGraph Agent**:
   - Manages stateful conversations to guide users through logging interactions.
   - Uses tool calling to search HCP records, update staged interaction records, and commit to the database.

## Authentication Flow

1. User logs in with username & password.
2. API verifies credentials, creates JWT Access Token signed with `SECRET_KEY`, and returns it.
3. Client stores token and appends it as `Authorization: Bearer <token>` in subsequent requests.
4. FastAPI dependency (`get_current_user`) decodes the token and authenticates database session context.

## Tenant Isolation

Every HCP and interaction is owned by a `users.id` foreign key. API routes never accept user ownership from the request body; they derive it from the authenticated JWT user and pass it into services and repositories.

Tenant-scoped safeguards:

- HCP list, search, and detail queries filter by `HCP.user_id`.
- Interaction list and detail queries filter by `Interaction.user_id`.
- Interaction creation first verifies that the target HCP belongs to the authenticated user.
- LangGraph HCP lookup and save tools receive `user_id` from `RunnableConfig` and run user-scoped repository queries.
- Chat sessions are stored by `user_id -> session_id` so reused session IDs cannot leak another user's state.

## AI Data Integrity Rules

The LangGraph workflow now treats structured CRM fields as source-of-truth records rather than generated text. The extractor only persists values that come from user input, CRM lookups, or backend tool responses. Any missing structured field stays `NULL` in the backend and is rendered as `Not Provided` or an explicit `Unknown`, `Missing`, or `Not Found` state in the UI.

Doctor titles are preserved exactly as entered when shown to the user. The agent may normalize titles only for lookup, but it must not rewrite the visible doctor name after validation or save.

## Save and Refresh Flow

After an interaction is confirmed and saved, the backend returns a structured summary payload plus AI insights derived only from the extracted conversation data. The frontend renders the success card in the conversation view and emits a dashboard refresh event so the logged interactions feed and doctor cards stay current without changing the existing tab-based layout.
