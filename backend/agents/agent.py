from langchain.agents.factory import create_agent
from langchain_groq import ChatGroq
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from config import require_env, require_non_empty
from core.logger import logger
from tools.sales_tools import (
    check_lead_exists,
    get_product_info,
    save_conversation,
    save_lead,
    send_followup_email,
)

tools = [
    save_lead,
    check_lead_exists,
    get_product_info,
    save_conversation,
    send_followup_email,
]

SYSTEM_PROMPT = (
    "You are a helpful sales agent. Your job is to understand customer needs, "
    "provide product information, capture their details as leads, and send "
    "follow-up emails. Always be polite and professional."
)

MAX_MESSAGE_LENGTH = 2000


def _truncate_message(message: str) -> str:
    if len(message) > MAX_MESSAGE_LENGTH:
        logger.warning(
            "Message truncated from %d to %d characters",
            len(message),
            MAX_MESSAGE_LENGTH,
        )
        return message[:MAX_MESSAGE_LENGTH]
    return message


def _get_agent():
    api_key = require_env("GROQ_API_KEY")

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.7,
        api_key=api_key,
    )

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )


def get_response(user_message: str) -> str:
    require_non_empty(user_message, "User message")
    user_message = _truncate_message(user_message)

    result = _invoke_with_retry(user_message=user_message)

    messages = result.get("messages", [])
    response = messages[-1].content if messages else ""
    logger.info("Agent response: %d characters", len(response))
    return response


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(3),
    retry=retry_if_exception_type(RuntimeError),
    reraise=True,
    before_sleep=lambda retry_state: logger.warning(
        "Groq agent failed (attempt %d), retrying in 3s...",
        retry_state.attempt_number,
    ),
)
def _invoke_with_retry(user_message: str) -> dict:
    agent = _get_agent()
    try:
        return agent.invoke({"messages": [{"role": "user", "content": user_message}]})
    except Exception as e:
        error_str = str(e).lower()
        if "rate" in error_str or "limit" in error_str or "429" in error_str:
            raise RuntimeError("Groq rate limit hit, retrying...") from e
        raise RuntimeError(f"Groq agent failed: {e}") from e
