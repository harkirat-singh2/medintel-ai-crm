from typing import List, Dict, Any, Optional, Annotated
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class InteractionDraft(TypedDict, total=False):
    hcp_name: Optional[str]
    hcp_id: Optional[str]
    date: Optional[str]
    time: Optional[str]
    products_discussed: List[str]
    topics_discussed: List[str]
    sentiment: Optional[str]
    samples_distributed: List[Dict[str, Any]]
    materials_shared: List[Dict[str, Any]]
    outcomes: Optional[str]
    notes: Optional[str]


class AgentState(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    intent: Optional[str]
    extracted_data: InteractionDraft
    missing_fields: List[str]
    validation_errors: Dict[str, str]
    summary: Optional[str]
    ai_insights: List[str]
    follow_ups: List[Dict[str, Any]]
    saved_interaction: Optional[Dict[str, Any]]
    is_validated: bool
    confirmed: bool
    user_id: Optional[str]
    hcp_creation_data: Optional[Dict[str, Any]]
