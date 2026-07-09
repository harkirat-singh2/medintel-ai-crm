import logging
from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END

from app.langgraph.state import AgentState
from app.langgraph.nodes import (
    intent_detection_node,
    entity_extraction_node,
    validation_node,
    missing_info_node,
    summarization_node,
    recommendation_node,
    interaction_logger_node,
    edit_flow_node,
    hcp_creation_node,
)

logger = logging.getLogger(__name__)


def is_confirmation_message(message: str) -> bool:
    """Helper to detect confirmation intent."""
    if not message:
        return False
    msg = str(message).strip().lower().replace(".", "").replace(",", "").replace("!", "")
    
    # Ignore meeting reporting keywords to prevent false positives
    for ignore in ["met with", "meeting", "doctor", "dr ", "dr.", "hcp"]:
        if ignore in msg:
            return False
            
    confirm_words = {
        "yes", "yes please", "confirm", "save", "go ahead",
        "create log", "log it", "proceed", "done", "yes save it",
        "confirm save", "save it", "please save"
    }
    if msg in confirm_words:
        return True
        
    if msg.startswith("yes") or msg.startswith("confirm") or msg.startswith("save") or msg.startswith("proceed"):
        return True
        
    for phrase in ["confirm", "save", "log it", "go ahead", "proceed", "create log", "log this"]:
        if phrase in msg:
            return True
            
    return False


def route_by_intent(state: AgentState) -> str:
    """Determine routing based on classified intent."""
    logger.info(f"[ROUTER] route_by_intent check: is_validated={state.get('is_validated')}")
    
    # Check if conversational doctor registration flow is active
    hcp_creation = state.get("hcp_creation_data")
    if hcp_creation and hcp_creation.get("status") in ["ask", "collecting"]:
        logger.info("[ROUTER] active HCP creation flow detected -> routing to hcp_creation")
        return "hcp_creation"
        
    last_msg = state["messages"][-1].content if state.get("messages") else ""
    if state.get("is_validated", False) and is_confirmation_message(last_msg):
        logger.info("[ROUTER] validated state + confirmation message detected -> direct route to log_record")
        return "log_record"
        
    intent = state.get("intent")
    logger.info(f"[ROUTER] classified intent is: {intent}")
    
    if intent == "EDIT_INTERACTION":
        return "edit_flow"
    elif intent == "SEARCH_HCP":
        return "validation"  # resolve matching doctors
    else:
        # Default chat / log interaction flows through extraction
        return "extraction"


def route_by_validation(state: AgentState) -> str:
    """Determine routing based on validation checks."""
    logger.info(f"[ROUTER] route_by_validation check: is_validated={state.get('is_validated')}, confirmed={state.get('confirmed')}")
    if state.get("is_validated", False):
        last_msg = state["messages"][-1].content if state.get("messages") else ""
        # Auto-save immediately if confirmed flag is set (e.g. newly created doctor)
        if is_confirmation_message(last_msg) or state.get("confirmed", False):
            logger.info("[ROUTER] validation passed + user confirmed or auto-save triggered -> direct route to log_record")
            return "log_record"
        return "summarize"
    else:
        return "missing_info"


def route_hcp_creation(state: AgentState) -> str:
    """Determine routing after hcp_creation_node."""
    hcp_creation = state.get("hcp_creation_data")
    if not hcp_creation or hcp_creation.get("status") not in ["ask", "collecting"]:
        logger.info("[ROUTER] route_hcp_creation: HCP creation complete or declined -> routing to validation")
        return "validation"
    else:
        logger.info("[ROUTER] route_hcp_creation: HCP creation in progress -> routing to END")
        return "end"


def build_agent_graph() -> StateGraph:
    """Build and compile the LangGraph workflow."""
    workflow = StateGraph(AgentState)

    # 1. Define Nodes
    workflow.add_node("intent_detection", intent_detection_node)
    workflow.add_node("extraction", entity_extraction_node)
    workflow.add_node("validation", validation_node)
    workflow.add_node("missing_info", missing_info_node)
    workflow.add_node("summarize", summarization_node)
    workflow.add_node("recommend", recommendation_node)
    workflow.add_node("log_record", interaction_logger_node)
    workflow.add_node("edit_flow", edit_flow_node)
    workflow.add_node("hcp_creation", hcp_creation_node)

    # 2. Set Entrypoint
    workflow.set_entry_point("intent_detection")

    # 3. Add Edges
    workflow.add_conditional_edges(
        "intent_detection",
        route_by_intent,
        {
            "extraction": "extraction",
            "edit_flow": "edit_flow",
            "validation": "validation",
            "log_record": "log_record",
            "hcp_creation": "hcp_creation",
        }
    )

    workflow.add_edge("extraction", "validation")
    workflow.add_edge("edit_flow", "validation")

    workflow.add_conditional_edges(
        "hcp_creation",
        route_hcp_creation,
        {
            "validation": "validation",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "validation",
        route_by_validation,
        {
            "summarize": "summarize",
            "missing_info": "missing_info",
            "log_record": "log_record",
        }
    )

    workflow.add_edge("summarize", "recommend")
    workflow.add_edge("recommend", "missing_info")  # Present summary + confirm question
    workflow.add_edge("log_record", END)
    workflow.add_edge("missing_info", END)

    return workflow.compile()


# Compiled agent instance
agent_app = build_agent_graph()
