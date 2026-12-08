import logging
from langchain_core.messages import HumanMessage, SystemMessage

from graph.prompts.result_prompt import RESULT_SYSTEM_PROMPT
from graph.state import AgentState
from llm.llm import get_gemini
from schemas.result import ResultResponse
from services.messaging.client_service import ClientService
from utils.history_utils import get_chat_history
from utils.llm_utils import extract_token_usage

logger = logging.getLogger(__name__)


def result_node(state: AgentState) -> dict:
    """
    Handle laboratory test result inquiries using Gemini Tool Calling.

    Flow:
        Get Conversation Context
        → Load Chat History
        → Build System Prompt
        → Gemini Tool Calling (ResultResponse)
        → Return State
    """
    page_id = state.get("page_id")
    sender_id = state.get("sender_id")
    platform_id = state.get("platform_id")
    user_message = state.get("user_message", "")
    current_summary = state.get("summary") or ""
    last_bot_message = state.get("last_bot_message") or ""

    # Load conversation context
    client_service = ClientService(
        platform_id=platform_id,
        page_id=page_id,
        sender_id=sender_id,
    )
    history, recent_history = get_chat_history(state, client_service)

    # Build prompt
    system_prompt = f"""
{RESULT_SYSTEM_PROMPT}

====================
ALREADY COLLECTED
====================
Summary:
{current_summary or "(None)"}

Last Bot Message:
{last_bot_message or "(None)"}

====================
RECENT CONVERSATION
====================
{recent_history or "(None)"}
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message),
    ]

    fallback = "للاستعلام عن نتيجة التحاليل، تواصل مع خدمة عملاء Labcare على واتساب 01101060077."

    try:
        llm = get_gemini().bind_tools(
            [ResultResponse],
            tool_choice="any",
        )
        response = llm.invoke(messages)

        tool_calls = getattr(response, "tool_calls", [])
        if tool_calls:
            for tc in tool_calls:
                name = tc.get("name")
                args = tc.get("args", {})

                if name == "ResultResponse":
                    reply = args.get("reply")
                    if not isinstance(reply, str) or not reply.strip():
                        continue
                    return {
                        "response": reply,
                        "summary": args.get("summary", current_summary),
                        "last_bot_message": reply,
                    }

        # Fallback if no usable ResultResponse was returned
        return {
            "response": fallback,
            "summary": current_summary,
            "last_bot_message": fallback,
        }

    except Exception:
        logger.exception("[RESULT NODE] LLM Error | sender_id=%s", sender_id)
        return {
            "response": fallback,
            "summary": current_summary,
            "last_bot_message": fallback,
        }