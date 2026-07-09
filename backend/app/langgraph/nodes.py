import os
import json
import logging
import uuid
from datetime import datetime, date as dt_date
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig

from app.llm.groq import get_llm
from app.langgraph.state import AgentState, InteractionDraft
from app.langgraph.tools import search_hcp_tool, log_interaction_tool, edit_interaction_tool

logger = logging.getLogger(__name__)

# ==========================================
# Pydantic Schemas for Structured LLM Outputs
# ==========================================

class IntentClassification(BaseModel):
    intent: Literal["LOG_INTERACTION", "SEARCH_HCP", "EDIT_INTERACTION", "GENERAL_CHAT"] = Field(
        ...,
        description="The primary intent of the user message."
    )
    confidence: float = Field(..., description="Confidence score from 0.0 to 1.0.")


class SampleItem(BaseModel):
    product: str
    quantity: int


class MaterialItem(BaseModel):
    name: str
    url: Optional[str] = None


class ExtractedInteraction(BaseModel):
    hcp_name: Optional[str] = Field(None, description="Name of the doctor/healthcare professional.")
    date: Optional[str] = Field(None, description="Date of the meeting (YYYY-MM-DD or relative like 'today', 'yesterday').")
    time: Optional[str] = Field(None, description="Time of the meeting (HH:MM:SS or relative like 'afternoon').")
    products_discussed: List[str] = Field(default_factory=list, description="List of medicines or medical products discussed.")
    topics_discussed: List[str] = Field(default_factory=list, description="List of discussion topics (e.g. efficacy, safety, study results).")
    sentiment: Optional[str] = Field(None, description="Sentiment of the interaction (Positive, Neutral, Negative).")
    samples_distributed: List[SampleItem] = Field(default_factory=list, description="Any medical samples given to the HCP.")
    materials_shared: List[MaterialItem] = Field(default_factory=list, description="Any clinical trial sheets, brochures, or papers shared.")
    outcomes: Optional[str] = Field(None, description="Agreements or decisions reached during the meeting.")
    notes: Optional[str] = Field(None, description="General descriptive notes or thoughts.")


UNKNOWN_TEXT_VALUES = {
    "",
    "unknown",
    "n/a",
    "na",
    "none",
    "null",
    "not provided",
    "not available",
    "unspecified",
}


def clean_text_value(value: Any) -> Any:
    if value is None:
        return None
    if not isinstance(value, str):
        return value

    cleaned = value.strip()
    if cleaned.lower() in UNKNOWN_TEXT_VALUES:
        return None
    return cleaned


def clean_string_list(values: Any) -> List[str]:
    cleaned_values: List[str] = []
    if not values:
        return cleaned_values

    for value in values:
        cleaned = clean_text_value(value)
        if isinstance(cleaned, str) and cleaned:
            cleaned_values.append(cleaned)

    return cleaned_values


def format_display_date(value: Any) -> str:
    if not value:
        return "Not Provided"

    if hasattr(value, "strftime"):
        try:
            return value.strftime("%d %b %Y")
        except Exception:
            return str(value)

    if isinstance(value, str):
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d")
            return parsed.strftime("%d %b %Y")
        except ValueError:
            return value

    return str(value)


def format_display_time(value: Any) -> str:
    if not value:
        return "Not Provided"

    if hasattr(value, "strftime"):
        try:
            return value.strftime("%I:%M %p")
        except Exception:
            return str(value)

    if isinstance(value, str):
        for time_format in ("%H:%M:%S", "%H:%M"):
            try:
                parsed = datetime.strptime(value, time_format)
                return parsed.strftime("%I:%M %p")
            except ValueError:
                continue
        return value

    return str(value)


def build_summary_from_draft(draft: Dict[str, Any]) -> str:
    doctor_name = draft.get("hcp_name") or "Unknown doctor"
    date_text = format_display_date(draft.get("date"))

    parts: List[str] = [f"Interaction with {doctor_name} on {date_text}."]

    products = draft.get("products_discussed") or []
    topics = draft.get("topics_discussed") or []
    sentiment = draft.get("sentiment")
    outcomes = draft.get("outcomes")
    notes = draft.get("notes")

    if products:
        parts.append(f"Products discussed: {', '.join(products)}.")
    if topics:
        parts.append(f"Topics discussed: {', '.join(topics)}.")
    if sentiment:
        parts.append(f"Sentiment: {sentiment}.")
    if outcomes:
        parts.append(f"Outcome: {outcomes}.")
    if notes:
        parts.append(f"Notes: {notes}.")

    return " ".join(parts)


def build_ai_insights(draft: Dict[str, Any]) -> List[str]:
    insights: List[str] = []
    products = draft.get("products_discussed") or []
    topics = draft.get("topics_discussed") or []
    sentiment = str(draft.get("sentiment") or "").strip().lower()
    notes = str(draft.get("notes") or "").strip()
    outcomes = str(draft.get("outcomes") or "").strip()

    if sentiment.startswith("pos"):
        focus = products[0] if products else (topics[0] if topics else "the discussed topic")
        insights.append(f"Doctor showed positive interest in {focus}.")
    elif sentiment.startswith("neg"):
        insights.append("Doctor expressed concerns during the conversation.")
    elif sentiment.startswith("neu"):
        insights.append("Conversation remained neutral and informational.")

    if topics:
        insights.append(f"Main discussion focused on {topics[0]}.")

    action_source = outcomes or notes
    lowered_action_source = action_source.lower()
    if action_source and any(keyword in lowered_action_source for keyword in ["follow up", "follow-up", "schedule", "send", "share"]):
        insights.append(f"Recommended action: {action_source.rstrip('.')}.")

    if not insights:
        insights.append("No additional insight could be derived from the extracted conversation data.")

    return insights[:3]


# ==========================================
# Node Implementations
# ==========================================

def normalize_hcp_name(name: str) -> str:
    """Normalize HCP name by stripping common titles and extra whitespace."""
    if not name:
        return ""
    name_clean = name.strip()
    for title in ["dr.", "dr", "doctor", "mr.", "mr", "ms.", "ms", "mrs.", "mrs"]:
        if name_clean.lower().startswith(title + " "):
            name_clean = name_clean[len(title) + 1:].strip()
        elif name_clean.lower().startswith(title):
            name_clean = name_clean[len(title):].strip()
    return name_clean


def has_hcp_title(name: Optional[str]) -> bool:
    if not name:
        return False
    lower_name = name.strip().lower()
    titles = ("dr ", "dr. ", "doctor ", "prof ", "prof. ", "mr ", "mr. ", "ms ", "ms. ", "mrs ", "mrs. ")
    return lower_name.startswith(titles)


def choose_display_hcp_name(extracted_name: str, stored_name: str) -> str:
    if has_hcp_title(extracted_name):
        return extracted_name
    if has_hcp_title(stored_name):
        return stored_name
    return stored_name or extracted_name


async def intent_detection_node(state: AgentState) -> Dict[str, Any]:
    """Classifies the user's intent."""
    last_message = state["messages"][-1].content
    logger.info(f"[NODE] intent_detection_node START: last_message='{last_message}'")
    
    try:
        llm = get_llm(temperature=0.0)
        structured_llm = llm.with_structured_output(IntentClassification)
        prompt = (
            "Determine user intent. "
            "If user is reporting a meeting details, doctor interaction, or supplying details, choose LOG_INTERACTION. "
            "If searching doctors, choose SEARCH_HCP. "
            "If requesting edits/modifications to the staged values, choose EDIT_INTERACTION. "
            "Otherwise choose GENERAL_CHAT."
        )
        result = await structured_llm.ainvoke([
            ("system", prompt),
            ("human", last_message)
        ])
        intent = result.intent
    except Exception as e:
        logger.error(f"Error in intent_detection_node: {e}")
        # Default fallback
        intent = "LOG_INTERACTION"

    logger.info(f"[NODE] intent_detection_node END: intent={intent}")
    return {"intent": intent}


async def entity_extraction_node(state: AgentState) -> Dict[str, Any]:
    """Extracts CRM fields from the message history using structured output."""
    last_message = state["messages"][-1].content
    logger.info(f"[NODE] entity_extraction_node START: last_message='{last_message}'")
    
    current_draft = state.get("extracted_data") or {}
    
    # Avoid re-running extraction on confirmation
    from app.langgraph.graph import is_confirmation_message
    if is_confirmation_message(last_message):
        logger.info("[NODE] entity_extraction_node: Skip extraction for confirmation message.")
        return {"extracted_data": current_draft}
        
    try:
        llm = get_llm(temperature=0.0)
        structured_llm = llm.with_structured_output(ExtractedInteraction)
        
        system_prompt = f"""
You are an AI CRM Extraction Engine.

Extract every piece of information mentioned by the user.

Today's date is {datetime.now().strftime("%Y-%m-%d")}.

Rules:

1. Never invent facts.

2. Extract doctor names exactly as written.

3. Convert:
- today
- yesterday
- tomorrow

into YYYY-MM-DD.

4. If a list has no values return [].

Never return null for

products_discussed
topics_discussed
samples_distributed
materials_shared

5. Unknown string fields may be null.

6. Infer sentiment from conversation.

Examples

User:
I met Dr. Sarah today.

Output

hcp_name = "Dr. Sarah"

date = "{datetime.now().strftime("%Y-%m-%d")}"

User:
Doctor liked the product.

sentiment = "Positive"

Return ONLY valid JSON.
"""
        
        extracted = await structured_llm.ainvoke([
            ("system", system_prompt),
            ("human", last_message)
        ])
        logger.info(f"[NODE] entity_extraction_node: raw extracted model = {extracted}")
        
        # Merge new extractions into current draft (non-empty overrides)
        merged = current_draft.copy()
        
        new_name = clean_text_value(getattr(extracted, "hcp_name", None))
        if new_name and new_name != "":
            # Reset matching hcp_id if hcp_name is edited/changed
            if new_name != merged.get("hcp_name"):
                logger.info(f"[NODE] entity_extraction_node: HCP name changed from '{merged.get('hcp_name')}' to '{new_name}'. Clearing hcp_id.")
                merged["hcp_name"] = new_name
                merged["hcp_id"] = None
        
        for field in ["date", "time", "sentiment", "outcomes", "notes"]:
            val = clean_text_value(getattr(extracted, field, None))
            if val is not None and val != "":
                merged[field] = val
 
        if extracted.products_discussed:
            merged["products_discussed"] = list(dict.fromkeys(merged.get("products_discussed", []) + clean_string_list(extracted.products_discussed)))
            
        if extracted.topics_discussed:
            merged["topics_discussed"] = list(dict.fromkeys(merged.get("topics_discussed", []) + clean_string_list(extracted.topics_discussed)))
 
        if extracted.samples_distributed:
            merged["samples_distributed"] = merged.get("samples_distributed", []) + [s.model_dump() for s in extracted.samples_distributed]
 
        if extracted.materials_shared:
            merged["materials_shared"] = merged.get("materials_shared", []) + [m.model_dump() for m in extracted.materials_shared]
 
    except Exception as e:
        logger.error(f"Error in entity_extraction_node: {e}")
        merged = current_draft
        return {
            "messages": [],
            "extracted_data": current_draft,
            "extraction_error": str(e)
        }
 
    logger.info(f"[NODE] entity_extraction_node END: extracted_data={merged}")
    return {"extracted_data": merged}


async def validation_node(state: AgentState, config: RunnableConfig) -> Dict[str, Any]:
    """Validates extracted data (resolves HCP ID and normalizes dates)."""
    logger.info(f"[NODE] validation_node START: extracted_data={state.get('extracted_data')}")
    db_session = config.get("configurable", {}).get("db_session")
    user_id = state.get("user_id") or config.get("configurable", {}).get("user_id")
    draft = state.get("extracted_data") or {}
    
    errors = {}
    hcp_id = draft.get("hcp_id")
    hcp_name = draft.get("hcp_name")
    
    if not hcp_name:
        errors["hcp_name"] = "Doctor name is missing. Please provide the doctor's name so I can look them up or create a new profile."
    elif hcp_id:
        logger.info(f"[NODE] validation_node: HCP already resolved: hcp_id={hcp_id}, hcp_name={hcp_name}")
    elif db_session:
        # Normalize and search matching doctors
        normalized_query = normalize_hcp_name(hcp_name)
        logger.info(f"[NODE] validation_node: Searching database for normalized query: '{normalized_query}' (extracted: '{hcp_name}')")
        
        hcps = await search_hcp_tool(normalized_query, str(user_id), db_session)
        if not hcps:
            errors["hcp_not_found"] = (
                f"No HCP matching '{hcp_name}' was found in your CRM. "
                "You can ask me to create a new HCP profile instead."
            )
        elif len(hcps) > 1:
            # Multiple matches
            matches_str = ", ".join(f"{h['name']} at {h['hospital']}" for h in hcps)
            errors["hcp_not_found"] = f"Multiple doctors match '{hcp_name}'. Please specify which one (e.g. {matches_str})."
            logger.info(f"[NODE] validation_node: Multiple matching doctors found: {hcps}")
        else:
            # Pick the single match
            hcp_id = hcps[0]["id"]
            draft["hcp_id"] = hcp_id
            draft["hcp_name"] = choose_display_hcp_name(hcp_name, hcps[0]["name"])
            logger.info(f"[NODE] validation_node: Found single matching doctor: name={draft['hcp_name']}, id={hcp_id}")
            
    # Validate date format (YYYY-MM-DD)
    date_str = draft.get("date")
    if not date_str:
        errors["date"] = "Interaction date is missing."
    else:
        try:
            # Try parsing date to make sure it's valid
            if isinstance(date_str, str):
                parsed_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                draft["date"] = parsed_date
        except ValueError:
            errors["date"] = "Date must be in YYYY-MM-DD format."

    # Normalize time if present
    time_str = draft.get("time")
    if time_str and isinstance(time_str, str):
        try:
            # Parse time format
            parsed_time = datetime.strptime(time_str, "%H:%M:%S").time()
            draft["time"] = parsed_time
        except ValueError:
            try:
                parsed_time = datetime.strptime(time_str, "%H:%M").time()
                draft["time"] = parsed_time
            except ValueError:
                # Default to None or keep string, but database model has Time type
                draft["time"] = None

    is_validated = len(errors) == 0
    return {
        "extracted_data": draft,
        "validation_errors": errors,
        "is_validated": is_validated
    }


async def missing_info_node(state: AgentState) -> Dict[str, Any]:
    """Formulates follow-up queries prompting the user for missing details."""
    logger.info(f"[NODE] missing_info_node START: validation_errors={state.get('validation_errors')}")
    errors = state.get("validation_errors") or {}
    draft = state.get("extracted_data") or {}
    
    missing = []
    hcp_creation = state.get("hcp_creation_data")
    
    # If doctor is not found in DB and not already in creation flow, prompt to register
    if "hcp_not_found" in errors and not hcp_creation:
        hcp_name = draft.get("hcp_name", "this doctor")
        response_text = f"I could not find **{hcp_name}** in your CRM. Would you like me to create a new HCP profile?"
        hcp_creation = {
            "name": hcp_name,
            "specialty": None,
            "hospital": None,
            "email": None,
            "phone": None,
            "status": "ask"
        }
        logger.info(f"[NODE] missing_info_node: Prompting user to create doctor profile for '{hcp_name}'")
        return {
            "messages": [AIMessage(content=response_text)],
            "missing_fields": ["HCP Registration"],
            "hcp_creation_data": hcp_creation
        }
        
    if "hcp_name" in errors:
        missing.append("HCP Name")
    if "date" in errors:
        missing.append("Date of interaction")

    if missing:
        field_list = ", ".join(missing)
        response_text = f"I've extracted most of the meeting details, but I'm missing some required information: **{field_list}**. Could you please provide them?"
    else:
        response_text = (
            "I've extracted the meeting details. Please review them in the Live AI Extraction panel. "
            "Would you like me to save this interaction to the CRM?"
        )

    logger.info(f"[NODE] missing_info_node END: response_text='{response_text}', missing_fields={missing}")
    return {
        "messages": [AIMessage(content=response_text)],
        "missing_fields": missing
    }


async def summarization_node(state: AgentState) -> Dict[str, Any]:
    """Generates a professional CRM interaction summary."""
    logger.info(f"[NODE] summarization_node START: extracted_data={state.get('extracted_data')}")
    draft = state.get("extracted_data") or {}

    summary = build_summary_from_draft(draft)

    logger.info(f"[NODE] summarization_node END: summary='{summary}'")
    return {"summary": summary}


async def recommendation_node(state: AgentState) -> Dict[str, Any]:
    """Builds AI insights from the extracted conversation data only."""
    logger.info(f"[NODE] recommendation_node START: extracted_data={state.get('extracted_data')}")
    draft = state.get("extracted_data") or {}
    draft_copy = draft.copy()
    ai_insights = build_ai_insights(draft)
    draft_copy["ai_insights"] = ai_insights
    logger.info(f"[NODE] recommendation_node END: ai_insights={ai_insights}")
    return {"ai_insights": ai_insights, "extracted_data": draft_copy}


async def interaction_logger_node(state: AgentState, config: RunnableConfig) -> Dict[str, Any]:
    """Commits the staged interaction draft to the database."""
    logger.info(f"[NODE] interaction_logger_node START: user_id={state.get('user_id')}, extracted_data={state.get('extracted_data')}")
    db_session = config.get("configurable", {}).get("db_session")
    user_id = state.get("user_id") or config.get("configurable", {}).get("user_id")
    draft = state.get("extracted_data")
    
    if not db_session or not user_id or not draft or not draft.get("hcp_id"):
        logger.error("[NODE] interaction_logger_node FAILED: missing session parameters.")
        return {"messages": [AIMessage(content="Failed to log interaction due to missing database session context.")]}

    try:
        result = await log_interaction_tool(user_id, draft, db_session)
        products = result.get("products") or []
        topics = result.get("topics") or []
        samples = result.get("samples") or []
        materials = result.get("materials") or []
        follow_ups = result.get("follow_ups") or []
        ai_insights = state.get("ai_insights") or build_ai_insights(draft)

        reply_lines = [
            "Interaction Logged Successfully!",
            "",
            "Doctor:",
            f"{result.get('hcp_name') or draft.get('hcp_name') or 'Not Provided'}",
            "",
            "Date:",
            format_display_date(result.get("date") or draft.get("date")),
            "",
            "Time:",
            format_display_time(result.get("time") or draft.get("time")),
            "",
            "Product Discussed:",
            *([f"- {item}" for item in products] if products else ["Not Provided"]),
            "",
            "Topics Discussed:",
            *([f"- {item}" for item in topics] if topics else ["Not Provided"]),
            "",
            "Samples Distributed:",
            *(
                [f"- {sample['product']} x{sample['quantity']}" for sample in samples]
                if samples else ["Not Provided"]
            ),
            "",
            "Materials Shared:",
            *([f"- {item['name']}" for item in materials] if materials else ["Not Provided"]),
            "",
            "Sentiment:",
            f"{result.get('sentiment') or draft.get('sentiment') or 'Not Provided'}",
            "",
            "Follow-up:",
            *([f"- {item['task']}" for item in follow_ups] if follow_ups else ["Not Provided"]),
            "",
            "Interaction ID:",
            str(result.get("interaction_id") or result.get("id") or "Not Provided"),
        ]
        reply = "\n".join(reply_lines)
    except Exception as e:
        logger.error(f"Failed logging interaction: {e}")
        reply = f"Error saving interaction record to the database: {str(e)}"
        result = {}
        ai_insights = state.get("ai_insights") or []

    saved = bool(result)
    logger.info(f"[NODE] interaction_logger_node END: confirmed={saved}, reply='{reply}'")
    return {
        "messages": [AIMessage(content=reply)],
        "confirmed": saved,
        "saved_interaction": result,
        "ai_insights": ai_insights,
    }


async def edit_flow_node(state: AgentState) -> Dict[str, Any]:
    """Applies modifications to the staged draft based on user feedback."""
    last_message = state["messages"][-1].content
    logger.info(f"[NODE] edit_flow_node START: last_message='{last_message}'")
    draft = state.get("extracted_data") or {}
    
    try:
        # LLM extracts the update fields
        llm = get_llm(temperature=0.0)
        structured_llm = llm.with_structured_output(ExtractedInteraction)
        extracted = await structured_llm.ainvoke(last_message)
        
        # Apply updates
        updates = {}
        for f in ["hcp_name", "date", "time", "sentiment", "outcomes", "notes"]:
            val = getattr(extracted, f, None)
            if val is not None and val != "":
                updates[f] = val
                
        updated_draft = edit_interaction_tool(draft, updates)
        reply = "I've updated the draft fields according to your instructions. Let me revalidate."
    except Exception as e:
        logger.error(f"Error in edit_flow_node: {e}")
        updated_draft = draft
        reply = "I couldn't parse the requested edits. Please try again."

    logger.info(f"[NODE] edit_flow_node END: updated_draft={updated_draft}")
    return {
        "messages": [AIMessage(content=reply)],
        "extracted_data": updated_draft,
        "is_validated": False  # force re-validation
    }


async def hcp_creation_node(state: AgentState, config: RunnableConfig) -> Dict[str, Any]:
    """Handles conversational creation of a new HCP profile."""
    logger.info(f"[NODE] hcp_creation_node START: hcp_creation_data={state.get('hcp_creation_data')}")
    db_session = config.get("configurable", {}).get("db_session")
    last_message = state["messages"][-1].content.strip()
    hcp_creation = state.get("hcp_creation_data") or {}
    status = hcp_creation.get("status", "ask")
    draft = state.get("extracted_data") or {}
    
    messages = []
    validation_errors = (state.get("validation_errors") or {}).copy()
    confirmed = state.get("confirmed", False)
    
    if status == "ask":
        # Check if user agreed to register
        agreement_words = {"yes", "sure", "ok", "yep", "yeah", "agree", "go ahead", "do it", "create"}
        agrees = last_message.lower().replace(".", "").strip() in agreement_words or any(w in last_message.lower() for w in ["yes", "create", "register", "sure", "ok"])
        
        if agrees:
            hcp_creation["status"] = "collecting"
            response_text = (
                f"Great! Let's register a new profile for **{hcp_creation['name']}**.\n\n"
                f"Please provide the doctor's **specialty** and **hospital** (email and phone are optional)."
            )
            messages.append(AIMessage(content=response_text))
        else:
            # User declined to create the doctor
            hcp_creation["status"] = "declined"
            response_text = (
                f"Understood. I will not register the doctor profile. "
                f"Without a registered profile, I cannot save the interaction details. "
                f"Please let me know how you'd like to proceed."
            )
            messages.append(AIMessage(content=response_text))
            
    elif status == "collecting":
        # LLM extracts doctor profile fields from the response
        try:
            llm = get_llm(temperature=0.0)
            
            # Simple schema for doctor registration fields
            class NewDoctorProfile(BaseModel):
                specialty: Optional[str] = Field(None, description="Specialty of the doctor, e.g. Cardiology, Pediatrics.")
                hospital: Optional[str] = Field(None, description="Hospital name.")
                email: Optional[str] = Field(None, description="Email address.")
                phone: Optional[str] = Field(None, description="Phone number.")
                
            structured_llm = llm.with_structured_output(NewDoctorProfile)
            extracted_profile = await structured_llm.ainvoke([
                (
                    "system",
                    "Extract only HCP profile fields explicitly stated by the user. "
                    "Never infer specialty, hospital, email, or phone. Use null for unknown fields.",
                ),
                ("human", last_message),
            ])
            
            # Update fields in hcp_creation
            for field in ["specialty", "hospital", "email", "phone"]:
                val = clean_text_value(getattr(extracted_profile, field, None))
                if val is not None and val != "":
                    hcp_creation[field] = val
        except Exception as e:
            logger.error(f"Error extracting profile info: {e}")
            
        # Check for required fields: specialty, hospital
        name = hcp_creation.get("name")
        specialty = hcp_creation.get("specialty")
        hospital = hcp_creation.get("hospital")
        
        if specialty and hospital:
            # We have the required info! Create the doctor profile in DB
            try:
                from app.models.hcp import HCP
                user_id = config.get("configurable", {}).get("user_id")
                if not user_id:
                    raise ValueError("Missing user context for HCP creation.")
                new_hcp = HCP(
                    user_id=uuid.UUID(str(user_id)),
                    name=name,
                    specialty=specialty,
                    hospital=hospital,
                    email=hcp_creation.get("email"),
                    phone=hcp_creation.get("phone")
                )
                db_session.add(new_hcp)
                await db_session.flush()
                
                # Clear creation data and validation errors, assign ID to draft
                hcp_id = str(new_hcp.id)
                draft["hcp_id"] = hcp_id
                hcp_creation = None
                
                if "hcp_not_found" in validation_errors:
                    del validation_errors["hcp_not_found"]
                if "hcp_name" in validation_errors:
                    del validation_errors["hcp_name"]
                    
                response_text = f"Doctor profile for **{name}** has been successfully registered!"
                messages.append(AIMessage(content=response_text))
                confirmed = True  # Automatically trigger saving interaction
                
            except Exception as e:
                if db_session:
                    await db_session.rollback()
                logger.error(f"Failed to create new doctor: {e}")
                response_text = f"Error registering doctor profile: {str(e)}"
                messages.append(AIMessage(content=response_text))
        else:
            # Missing details, prompt again
            missing_fields = []
            if not specialty:
                missing_fields.append("specialty")
            if not hospital:
                missing_fields.append("hospital")
            
            response_text = f"I've noted that. Please provide the remaining details: **{', '.join(missing_fields)}**."
            messages.append(AIMessage(content=response_text))
            
    logger.info(f"[NODE] hcp_creation_node END: hcp_creation_data={hcp_creation}, confirmed={confirmed}")
    return {
        "messages": messages,
        "hcp_creation_data": hcp_creation,
        "extracted_data": draft,
        "validation_errors": validation_errors,
        "is_validated": False,  # Re-validate
        "confirmed": confirmed
    }
