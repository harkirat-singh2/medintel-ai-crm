import uuid
import logging
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.messages import HumanMessage, AIMessage

from app.langgraph.graph import agent_app
from app.langgraph.state import AgentState

logger = logging.getLogger(__name__)

# Simple in-memory session store (user_id -> session_id -> AgentState)
# In production, this would be backed by Redis or PostgreSQL PostgresSaver
session_store: Dict[str, Dict[str, Dict[str, Any]]] = {}


class ChatService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def process_chat_message(
        self,
        user_id: uuid.UUID,
        message_text: str,
        session_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        # 1. Resolve or generate session ID
        if not session_id:
            session_id = str(uuid.uuid4())

        user_key = str(user_id)
        user_sessions = session_store.setdefault(user_key, {})

        # 2. Get or initialize state
        if session_id not in user_sessions:
            user_sessions[session_id] = {
                "messages": [],
                "intent": None,
                "extracted_data": {
                    "hcp_name": None,
                    "hcp_id": None,
                    "date": None,
                    "time": None,
                    "products_discussed": [],
                    "topics_discussed": [],
                    "sentiment": None,
                    "samples_distributed": [],
                    "materials_shared": [],
                    "outcomes": None,
                    "notes": None,
                },
                "missing_fields": [],
                "validation_errors": {},
                "summary": None,
                "ai_insights": [],
                "follow_ups": [],
                "saved_interaction": None,
                "is_validated": False,
                "confirmed": False,
                "user_id": str(user_id),
                "hcp_creation_data": None,
            }

        state = user_sessions[session_id]
        
        # Append the new human message to state
        state["messages"].append(HumanMessage(content=message_text))

        # 3. Configure run context
        config = {
            "configurable": {
                "thread_id": session_id,
                "db_session": self.db_session,
                "user_id": str(user_id),
            }
        }

        # 4. Invoke LangGraph
        try:
            updated_state = await agent_app.ainvoke(state, config=config)
            
            # Save updated state to store (deep copies or updates)
            user_sessions[session_id] = {
                "messages": updated_state.get("messages", []),
                "intent": updated_state.get("intent"),
                "extracted_data": updated_state.get("extracted_data", {}),
                "missing_fields": updated_state.get("missing_fields", []),
                "validation_errors": updated_state.get("validation_errors", {}),
                "summary": updated_state.get("summary"),
                "ai_insights": updated_state.get("ai_insights", []),
                "follow_ups": updated_state.get("follow_ups", []),
                "saved_interaction": updated_state.get("saved_interaction"),
                "is_validated": updated_state.get("is_validated", False),
                "confirmed": updated_state.get("confirmed", False),
                "user_id": updated_state.get("user_id"),
                "hcp_creation_data": updated_state.get("hcp_creation_data"),
            }
        except Exception as e:
            logger.error(f"Error executing agent graph: {e}")
            # Append fallback error message
            user_sessions[session_id]["messages"].append(
                AIMessage(content=f"An error occurred while processing: {str(e)}")
            )

        final_state = user_sessions[session_id]
        last_reply = final_state["messages"][-1].content

        # Convert date objects to string for JSON serialization compatibility
        extracted_copy = final_state["extracted_data"].copy()
        if extracted_copy.get("date") and not isinstance(extracted_copy["date"], str):
            extracted_copy["date"] = str(extracted_copy["date"])
        if extracted_copy.get("time") and not isinstance(extracted_copy["time"], str):
            extracted_copy["time"] = str(extracted_copy["time"])

        saved_interaction = final_state.get("saved_interaction")
        if saved_interaction:
            saved_interaction = saved_interaction.copy()
            if saved_interaction.get("date") and not isinstance(saved_interaction["date"], str):
                saved_interaction["date"] = str(saved_interaction["date"])
            if saved_interaction.get("time") and not isinstance(saved_interaction["time"], str):
                saved_interaction["time"] = str(saved_interaction["time"])
            if saved_interaction.get("follow_ups"):
                for follow_up in saved_interaction["follow_ups"]:
                    if follow_up.get("due_date") and not isinstance(follow_up["due_date"], str):
                        follow_up["due_date"] = str(follow_up["due_date"])

        return {
            "session_id": session_id,
            "reply": last_reply,
            "extracted_data": extracted_copy,
            "missing_fields": final_state["missing_fields"],
            "validation_errors": final_state["validation_errors"],
            "summary": final_state["summary"],
            "ai_insights": final_state.get("ai_insights", []),
            "saved_interaction": saved_interaction,
            "refresh_dashboard": bool(saved_interaction),
            "confirmed": final_state["confirmed"],
        }
