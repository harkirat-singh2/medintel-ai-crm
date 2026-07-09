# MedIntel AI CRM - Known Issues & Backlog

This document tracks developer notes on known issues, workarounds, and proposed improvements.

## 1. LLM Cold Starts and Rate Limits
- **Issue**: Groq API rate limits or cold-starts can occasionally delay node transitions in LangGraph.
- **Mitigation**: Implement robust retries with backoff in `langgraph/nodes.py`. Cache repetitive system prompts.

## 2. Multi-turn Entity Merging
- **Issue**: When a representative corrects a detail in multiple conversational turns, the extraction node should intelligently merge rather than override all fields.
- **Mitigation**: Add a state history merge logic to `EntityExtractionNode`.
