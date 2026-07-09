# MedIntel AI CRM - LangGraph Design

This document details the LangGraph state machine configuration, node flow transitions, and tools.

## State Graph Schema

```mermaid
stateDiagram-v2
    [*] --> IntentDetection
    IntentDetection --> EntityExtraction : if intent is log/chat
    IntentDetection --> SearchHCPTool : if intent is search
    IntentDetection --> EditFlow : if intent is edit
    
    EntityExtraction --> Validation
    Validation --> MissingInfo : if fields are missing
    Validation --> Summarization : if fields are complete
    
    MissingInfo --> Confirmation : ask user
    Summarization --> Recommendation
    Recommendation --> InteractionLogger
    InteractionLogger --> [*]
```

## Node Behaviors

1. **IntentDetectionNode**:
   - Parses the input text using a lightweight prompt structure to determine user goal:
     - `LOG_INTERACTION`: Start or update an interaction.
     - `SEARCH_HCP`: Query HCP database.
     - `GENERATE_FOLLOWUP`: Ask for follow-up details.
     - `CHAT`: General dialogue.

2. **EntityExtractionNode**:
   - Uses `gemma2-9b-it` structured generation (using Pydantic parser) to extract fields:
     - `hcp_name`, `date`, `time`, `products_discussed`, `topics_discussed`, `sentiment`, `follow_up`, `samples_distributed`, `materials_shared`, `outcomes`, `notes`.

3. **ValidationNode**:
   - Matches the extracted `hcp_name` against the Database using `search_hcp_tool`.
   - Normalizes date strings (e.g. "today" -> `2026-07-09`) and time strings.
   - Populates `validation_errors` or sets `is_validated = True`.

4. **MissingInfoNode**:
   - Compiles missing mandatory fields (e.g., HCP, Date, products).
   - Generates a prompt response guiding the representative to supply these details: "Could you specify the date of the meeting?"

5. **SummarizationNode**:
   - Prompts the LLM to write a concise, professional summary of the meeting.

6. **RecommendationNode**:
   - Generates follow-up tasks and due dates based on the discussions (e.g., "Send clinical info within 3 days").

7. **InteractionLoggerNode**:
   - Triggers the write operation. Commits the transaction to PostgreSQL.

## Tool Integrations

- **`SearchHCPTool`**: Queries the `hcps` table for matching names.
- **`LogInteractionTool`**: Stages or creates an interaction record.
- **`EditInteractionTool`**: Directly alters fields of the staged interaction record.
- **`GenerateFollowupTool`**: Creates tasks linked to the interaction.
- **`SummarizeInteractionTool`**: Summarizes context.
