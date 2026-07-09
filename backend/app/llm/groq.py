from langchain_groq import ChatGroq
from app.core.config import settings


def get_llm(temperature: float = 0.0) -> ChatGroq:
    """Get the standard ChatGroq LLM model configured for the application."""
    return ChatGroq(
        model_name="llama-3.3-70b-versatile",
        temperature=temperature,
        groq_api_key=settings.GROQ_API_KEY,
    )
