# MedIntel AI CRM - Decision Log

This log lists all high-impact engineering decisions, explaining why they were chosen, what alternatives were considered, and the trade-offs involved.

---

## Decision #01

**Date**: 2026-07-09

**Feature**: Async Python Backend Engine

**Decision**: Use FastAPI with Async SQLAlchemy (`postgresql+psycopg`) for high-concurrency database interactions.

**Reason**: FastAPI's async native support allows the application to handle numerous concurrent long-running LLM and database connections efficiently without blocking the main event loop.

**Alternatives**:

- Sync FastAPI + psycopg2: Simple to implement, but blocks workers on database I/O, reducing maximum throughput.
- Django: Highly structured, but carries unnecessary weight and has less native support for lightweight async workflow graphs.

**Pros**:

- High throughput and fast response times.
- Native async support aligns with LangGraph/LangChain async calls.

**Cons**:

- Added complexity in writing async tests and managing async session contexts.

**Future Improvements**: Implement connection pooling and query performance tracing.

---

## Decision #02

**Date**: 2026-07-09

**Feature**: LangGraph State Machine Design

**Decision**: Multi-node state machine using LangGraph rather than a single LLM call.

**Reason**: Splitting the AI CRM interaction into separate nodes (Intent Detection, Extraction, Validation, Missing Information, Summarization) ensures reliability, predictability, and allows human-in-the-loop interventions during the editing flow.

**Alternatives**:

- Single-prompt extraction: Simple, but highly prone to errors, hallucination, and fails to handle conversational turns (asking for missing information).

**Pros**:

- Modularity and precise flow control.
- Traceability: easy to debug which step failed.

**Cons**:

- Multiple round-trips to the LLM (mitigated by Groq's high-speed inference engine).

**Future Improvements**: Fine-tune prompts and optimize prompt caching.

---

## Decision #03

**Date**: 2026-07-09

**Feature**: Direct Bcrypt Hashing Integration

**Decision**: Replaced passlib's CryptContext with direct `bcrypt` library calls for password hashing and verification.

**Reason**: Passlib has been deprecated and contains severe compatibility issues with Python 3.10+ and modern bcrypt library versions, resulting in length assertion failures during hash verification.

**Alternatives**:

- Pin bcrypt to <4.0: Breaks builds on modern OS environments and introduces security vulnerabilities.
- Custom wrapping: Complex and redundant compared to direct `bcrypt` library usage.

**Pros**:

- Lightweight, up-to-date, secure, and fully compatible with all modern Python versions.

**Cons**:

- Manually encoding/decoding utf-8 strings for hashing.

**Future Improvements**: Implement Argon2 or pbkdf2 should regulatory guidelines require it.

---

## Decision #04

**Date**: 2026-07-09

**Feature**: SQLite-backed Offline Migration Generation

**Decision**: Using SQLite (`aiosqlite`) to temporarily run Alembic autogenerate revisions.

**Reason**: Minimizes development dependency on running local docker/postgresql daemons during structural prototyping while ensuring clean, compliant schema output.

**Alternatives**:

- Running local postgres server: Often unavailable during cold-starts or isolated developer sandboxes.
- Manual DDL writing: Prone to errors, breaks the migration chain.

**Pros**:

- Extremely fast development lifecycle.
- Offline-ready migration flow.

**Cons**:

- PostgreSQL-specific features (e.g. JSONB columns) are mapped to generic SQLite compatibility (e.g. JSON columns).

**Future Improvements**: Configure staging DB verification inside CI pipelines.

---

## Decision #05

**Date**: 2026-07-09

**Feature**: RunnableConfig Type Annotation in LangGraph Nodes

**Decision**: Using LangGraph's native `RunnableConfig` type to annotate the `config` argument in execution nodes.

**Reason**: LangGraph inspects node signatures. If the type is annotated with generic types (like `Dict[str, Any]`), the graph engine fails to recognize it as a configuration parameter, causing execution to fail with a `TypeError` for missing arguments.

**Alternatives**:

- Writing parameter-less nodes: Prevents injecting thread-level database sessions and transaction contexts.

**Pros**:

- Safe, standard type resolution.
- Resolves all compile-time warnings.

**Cons**:

- Requires importing `RunnableConfig` in `nodes.py`.

**Future Improvements**: Enforce signature checks in pre-commit linting.

---

## Decision #06

**Date**: 2026-07-09

**Feature**: Local Import Monkeypatching in LLM Tests

**Decision**: Patching `get_llm` at the module reference level (`app.langgraph.nodes.get_llm`) rather than global module level.

**Reason**: In Python, when a module does `from app.llm.groq import get_llm`, a local reference is bound. Monkeypatching the global `app.llm.groq` does not intercept the local reference.

**Alternatives**:

- Global environment mocks: Hard to control on a per-test basis.

**Pros**:

- Isolated, precise mocks.
- Zero network requests.

**Cons**:

- Relies on string path references in test code.

**Future Improvements**: Centralize mocking strategies in test wrappers.

---

## Decision #07

**Date**: 2026-07-09

**Feature**: Tab-based Routing on App State

**Decision**: Implemented tab-based routing within `App.tsx` state instead of adding React Router DOM.

**Reason**: A single-page dashboard application with fixed tab switches (Dashboard, Log Interaction) benefits from lighter dependencies, zero URL-sync edge cases, and faster component mounts.

**Alternatives**:

- React Router DOM: Overkill for a two-screen CRM workspace, adds unnecessary boilerplate.

**Pros**:

- Lightweight, zero routing latency.
- Component state (like active chat threads) is preserved cleanly.

**Cons**:

- No browser navigation history (back/forward keys).

## Decision #08

**Date**: 2026-07-09

**Feature**: Confirmation Routing and Title Normalization in LangGraph Conversational Agent

**Decision**: Added exact-phrase confirmation checking and keyword-filtering in `is_confirmation_message()`, alongside prefix stripping in `normalize_hcp_name()`.

**Reason**:

- Isolated user confirmations from meeting descriptions (preventing names containing "Confirm" from falsely triggering confirmation pathways).
- Bypassed LLM extraction and validation nodes completely on confirmation turns to prevent overwriting existing state variables with placeholder values.
- Strip titles like `Dr.` / `Dr` from user inputs before DB lookup, allowing fuzzy matching against title-less doctor directory records.

**Alternatives**:

- Always run the LLM: High latency and prone to state corruption if the LLM output is empty or defaults to placeholder values on brief messages.

**Pros**:

- Bulletproof state retention across multi-turn chats.
- Low latency on confirmation steps (skips 2 LLM invocations).

**Cons**:

- Relies on predefined title strings for normalization.

**Future Improvements**: Use a semantic classification model for intent detection if conversational variety expands.

## Decision #09

**Date**: 2026-07-09

**Feature**: Structured CRM Data Integrity and Title Preservation

**Decision**: Structured CRM fields must never be fabricated by the LLM. Missing values remain `NULL` until the user provides them or the CRM backend returns them. Doctor names are preserved exactly as entered for display, while normalization is used only for lookup.

**Reason**:

- Healthcare CRM records must be auditable and safe; silently inventing email, phone, hospital, follow-up dates, or sample counts corrupts the record.
- Preserving titles like `Dr.` avoids misleading the user and keeps interaction summaries aligned with the original conversation.

**Alternatives**:

- Auto-fill defaults: Convenient, but it creates false CRM records and weakens trust in the system.
- Strip titles on save: Simplifies matching, but it loses the user's original wording and produces incorrect presentation in the UI.

**Pros**:

- Clear separation between extracted, missing, and unknown fields.
- Safer healthcare-grade audit trail.
- Better alignment between chat summaries, the extraction panel, and doctor profile cards.

**Cons**:

- Some records may remain incomplete until a later turn or a manual edit.

**Future Improvements**: Add stronger field-level provenance tracking so the UI can show whether each value came from the user, the CRM, or a backend tool.

## Decision #10

**Date**: 2026-07-09

**Feature**: Optional HCP Contact Fields and Safe Inserts

**Decision**: HCP email and phone are optional fields in the schema, the database, and the UI. When they are missing, the API stores `NULL` instead of synthesizing placeholder values. HCP creation now rolls back the SQLAlchemy session on database errors before returning an API error.

**Reason**:

- Structured CRM data must remain faithful to source input and backend lookups.
- NULL is safer than a fabricated value for healthcare workflows and avoids downstream data integrity issues.
- Rolling back on failure prevents `PendingRollbackError` and keeps the request session reusable after a failed insert.

**Alternatives**:

- Force email/phone on create: Simpler validation, but it blocks valid partial profiles and encourages fake placeholders.
- Keep stale session state after insert failure: Leaves the session broken and can cascade into unrelated request failures.

**Pros**:

- Better compatibility with sparse CRM records.
- Less risk of invented contact data.
- Cleaner recovery after failed persistence.

**Cons**:

- Some HCP records may remain partially populated until later enrichment.

**Future Improvements**: Add provenance metadata for contact fields so the CRM can distinguish user-entered values from CRM-sourced values in audit views.

## Decision #11

**Date**: 2026-07-09

**Feature**: Tenant Isolation and Transaction Recovery

**Decision**: All HCP and interaction data access must be scoped by the authenticated user's `user_id`, including repository searches, ID-based reads, interaction creation, LangGraph lookup tools, and chat session state. Database write failures rollback the active SQLAlchemy session before returning API or agent errors.

**Reason**:

- Enterprise CRM users must never see or mutate another user's records, even if they know a UUID.
- Chat and AI lookup flows are part of the product data plane and require the same authorization boundaries as REST endpoints.
- A failed flush or constraint violation leaves SQLAlchemy sessions in a rollback-required state; explicit rollback prevents follow-on `PendingRollbackError` failures.

**Alternatives**:

- Filter only at route level: fragile because service, repository, and graph tool callers can bypass route assumptions.
- Trust HCP IDs from the request body: unsafe because UUID knowledge would become authorization.
- Let dependency cleanup rollback later: too late for multi-step agent flows that need to keep using the same session.

**Pros**:

- Strong defense in depth across API, service, repository, and LangGraph layers.
- Cross-user ID access returns `404` without leaking record existence.
- Failed saves no longer mark chat interactions as confirmed.

**Cons**:

- More explicit `user_id` parameters across internal methods.
- Test setup needs authenticated users for all data access paths.

**Future Improvements**: Move chat state persistence from process memory to Redis or PostgreSQL with the same `(user_id, session_id)` key boundary.

## Decision #12

**Date**: 2026-07-10

**Feature**: React Router DOM + React Query + Centralised API Layer

**Decision**: Replaced tab-state routing with `react-router-dom`, added `react-hot-toast` for notifications, introduced a single `src/lib/api.ts` fetch wrapper, and moved all server state to `@tanstack/react-query`.

**Reason**:

- URL-based routing enables deep-linking to HCP profiles (`/hcps/:id`) and interaction records (`/interactions/:id`) — essential for a production CRM where users share or bookmark records.
- React Query eliminates manual `useEffect`/`useState` fetch patterns, provides automatic caching, background refetch, and loading/error states with zero boilerplate.
- A single `api.ts` wrapper centralises auth headers, base URL, and 401 handling so no page needs to read `localStorage` directly.
- `react-hot-toast` replaces inline status state (`manualStatus`) with a single global notification layer, reducing per-page state by ~4 variables each.

**Alternatives**:

- Keep tab-state routing: no deep-linking, no browser back/forward, no shareable URLs.
- Keep raw `fetch` in each component: duplicated auth logic, inconsistent error handling.

**Pros**:

- Every page is now independently navigable and bookmarkable.
- Server state is cached and shared across pages (e.g. HCP list fetched once, reused on Dashboard and InteractionPage).
- All API errors surface as toasts without per-component error state.

**Cons**:

- `react-router-dom` adds ~25 kB to the bundle (acceptable for a production CRM).
- React Query requires `QueryClientProvider` at the root — a one-time setup cost.

**Future Improvements**: Add `react-query` devtools in development mode; consider `TanStack Router` for type-safe route params.
