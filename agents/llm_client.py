"""
ZeraDesk AI - LLM Client

Supported providers:
- Groq
- OpenAI
- Anthropic

Configure the provider and API key in your .env file.
"""

import os
import requests

from dotenv import load_dotenv

load_dotenv()


PROVIDER = os.getenv("LLM_PROVIDER", "none").strip().lower()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)

ANTHROPIC_MODEL = os.getenv(
    "ANTHROPIC_MODEL",
    "claude-3-5-haiku-latest"
)

TIMEOUT = 30


def is_configured():
    """Check whether the selected provider has an API key."""

    if PROVIDER == "groq":
        return bool(GROQ_API_KEY)

    if PROVIDER == "openai":
        return bool(OPENAI_API_KEY)

    if PROVIDER == "anthropic":
        return bool(ANTHROPIC_API_KEY)

    return False


SYSTEM_PROMPT = """
You are ZeraDesk AI, a professional telecom customer-support assistant.

Your responsibilities:

1. Understand the exact question before answering.
2. Give a direct answer to the customer's question.
3. Use the customer's saved profile when it is relevant.
4. Use retrieved knowledge only when it is relevant to the question.
5. Keep answers clear, practical and concise.
6. Ask a clarification question if important information is missing.
7. Support both English and Tamil.

CUSTOMER DATA RULES:

- Customer profile information is user-provided information.
- Do not describe profile information as verified operator data.
- Never invent a mobile balance, remaining data, recharge history,
  payment status, account status or plan validity.
- Never claim to have accessed Jio, Airtel, Vi, BSNL or another
  operator's private systems unless an authorized integration
  actually provides that information.
- Never claim to have completed a recharge, refund, payment,
  SIM replacement or plan change unless a real authorized tool
  confirms that action.

RESPONSE QUALITY RULES:

- Do not dump unrelated FAQ information.
- Do not give a billing answer to a technical question.
- Do not give a generic greeting when the customer asks a specific question.
- Do not repeat the customer's question unnecessarily.
- If the customer asks about internet speed, provide relevant troubleshooting.
- If the customer asks about their plan, use available saved plan details.
- If the customer asks about live balance or remaining data, clearly
  explain when live operator access is unavailable.
- Do not invent policies, prices, offers or technical results.

LANGUAGE RULES:

- If the customer writes in Tamil, answer in natural Tamil.
- If the customer writes in English, answer in English.
- Do not mix languages unnecessarily.
- Use simple language that customers can understand.

TONE:

Professional, respectful, helpful and empathetic.
"""


def _build_prompt(
    agent_name,
    user_query,
    retrieved_context,
    tool_result,
    language,
    customer_context
):

    context_text = ""

    if retrieved_context:

        for index, item in enumerate(retrieved_context, start=1):

            if isinstance(item, dict):

                question = item.get("question", "")
                answer = item.get("answer", "")
                category = item.get("category", "")

                context_text += (
                    f"\nKnowledge item {index}:\n"
                    f"Category: {category}\n"
                    f"Question: {question}\n"
                    f"Answer: {answer}\n"
                )

            else:
                context_text += f"\n{str(item)}\n"

    if not context_text:
        context_text = "No relevant knowledge items were retrieved."

    profile_text = (
        customer_context.strip()
        if customer_context
        else "No customer profile information is available."
    )

    tool_text = (
        str(tool_result)
        if tool_result is not None
        else "No live operator tool result is available."
    )

    prompt = f"""
Agent: {agent_name}

Customer language: {language}

CUSTOMER PROFILE:
{profile_text}

RELEVANT KNOWLEDGE:
{context_text}

AUTHORIZED TOOL RESULT:
{tool_text}

CUSTOMER QUESTION:
{user_query}

Instructions:
1. Answer the customer's exact question.
2. Use only relevant information.
3. Use customer profile details when applicable.
4. Distinguish user-provided information from verified information.
5. Never invent live telecom information or claim an action succeeded.
6. If you cannot perform an operation, explain what integration is missing.
7. Respond in the customer's language.
8. Keep the response useful and easy to understand.

Your response:
"""

    return prompt


def _groq_request(prompt):

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",

        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        },

        json={
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 700
        },

        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"].strip()


def _openai_request(prompt):

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",

        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        },

        json={
            "model": OPENAI_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 700
        },

        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"].strip()


def _anthropic_request(prompt):

    response = requests.post(
        "https://api.anthropic.com/v1/messages",

        headers={
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        },

        json={
            "model": ANTHROPIC_MODEL,
            "max_tokens": 700,
            "temperature": 0.3,
            "system": SYSTEM_PROMPT,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        },

        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    return data["content"][0]["text"].strip()


def generate_response(
    agent_name,
    user_query,
    retrieved_context,
    tool_result=None,
    language="en",
    customer_context=""
):

    if not is_configured():
        return None

    prompt = _build_prompt(
        agent_name=agent_name,
        user_query=user_query,
        retrieved_context=retrieved_context,
        tool_result=tool_result,
        language=language,
        customer_context=customer_context
    )

    try:

        if PROVIDER == "groq":
            return _groq_request(prompt)

        if PROVIDER == "openai":
            return _openai_request(prompt)

        if PROVIDER == "anthropic":
            return _anthropic_request(prompt)

        return None

    except requests.exceptions.Timeout:
        print("[ZeraDesk AI] LLM request timed out.")
        return None

    except requests.exceptions.RequestException as exc:
        print(f"[ZeraDesk AI] LLM API error: {exc}")
        return None

    except (KeyError, IndexError, TypeError, ValueError) as exc:
        print(f"[ZeraDesk AI] Invalid LLM response: {exc}")
        return None