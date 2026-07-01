from typing import Any, List

import httpx

from app.core.config import settings


DEFAULT_ASSISTANT_INSTRUCTIONS = (
    "You are a helpful general-purpose AI assistant inside a web chatbot. "
    "Answer clearly and directly. You can discuss AI, coding, business, study topics, "
    "documents, suppliers, products, and everyday questions. "
    "When uploaded document context is provided, use it when relevant and say when an "
    "answer depends on that context. Do not force every answer into supplier or pricing topics."
)


def generate_chat_response(prompt: str, history: List[dict], system_prompt: str = "", context: str = "") -> str:
    if settings.openai_api_key:
        live_reply = _generate_openai_response(prompt, history, system_prompt=system_prompt, context=context)
        if live_reply:
            return live_reply
        return _generate_local_response(prompt, history, system_prompt=system_prompt, context=context, live_model_unavailable=True)

    return _generate_local_response(prompt, history, system_prompt=system_prompt, context=context)


def _generate_openai_response(prompt: str, history: List[dict], system_prompt: str = "", context: str = "") -> str | None:
    payload = {
        "model": settings.openai_model,
        "input": _build_openai_input(prompt, history, system_prompt=system_prompt, context=context),
    }
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    url = f"{settings.openai_base_url.rstrip('/')}/responses"

    try:
        response = httpx.post(url, headers=headers, json=payload, timeout=settings.openai_timeout_seconds)
        response.raise_for_status()
    except httpx.HTTPError:
        return None

    return _extract_openai_text(response.json())


def _build_openai_input(prompt: str, history: List[dict], system_prompt: str = "", context: str = "") -> list[dict[str, str]]:
    instructions = DEFAULT_ASSISTANT_INSTRUCTIONS
    if system_prompt.strip():
        instructions = f"{instructions}\n\nAdditional behavior instructions:\n{system_prompt.strip()}"
    if context.strip():
        instructions = f"{instructions}\n\nUploaded document context:\n{context.strip()[:4000]}"

    messages = [{"role": "developer", "content": instructions}]
    for item in history[-12:]:
        role = item.get("role")
        content = str(item.get("content", "")).strip()
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})

    if not messages or messages[-1].get("role") != "user" or messages[-1].get("content") != prompt:
        messages.append({"role": "user", "content": prompt})

    return messages


def _extract_openai_text(data: dict[str, Any]) -> str | None:
    output_text = data.get("output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    parts: list[str] = []
    for item in data.get("output", []):
        if not isinstance(item, dict):
            continue
        for content in item.get("content", []):
            if not isinstance(content, dict):
                continue
            text = content.get("text")
            if isinstance(text, str) and text.strip():
                parts.append(text.strip())

    return "\n".join(parts) if parts else None


def _generate_local_response(
    prompt: str,
    history: List[dict],
    system_prompt: str = "",
    context: str = "",
    live_model_unavailable: bool = False,
) -> str:
    combined = " ".join([item.get("content", "") for item in history[-4:]])
    lower_prompt = (prompt + " " + combined + " " + context).lower()
    prefix = "I could not reach the configured live LLM, so I am using the local fallback.\n\n" if live_model_unavailable else ""

    if context:
        return (
            f"{prefix}Based on the uploaded knowledge, here is the most relevant answer to your question:\n\n"
            f"{context[:900]}\n\n"
            "Ask a more specific follow-up if you want me to narrow this to a decision, summary, or checklist."
        )

    if any(keyword in lower_prompt for keyword in ["llm", "large language model", "language model"]):
        return (
            f"{prefix}An LLM, or large language model, is an AI model trained on huge amounts of text so it can "
            "understand and generate language. It predicts useful next words from context, which lets it answer "
            "questions, summarize text, write code, translate, brainstorm, and explain concepts. ChatGPT is an "
            "example of an app built around LLM technology."
        )

    if any(keyword in lower_prompt for keyword in ["artificial intelligence", "what is ai", " ai "]):
        return (
            f"{prefix}Artificial intelligence is software designed to perform tasks that usually need human-like "
            "reasoning, pattern recognition, language understanding, or decision-making. Modern AI often uses "
            "machine learning models trained from data rather than hand-written rules for every situation."
        )

    if any(keyword in lower_prompt for keyword in ["code", "programming", "python", "javascript", "react", "fastapi"]):
        return (
            f"{prefix}I can help with coding questions. Share the goal, the code or error message, and what you "
            "expected to happen, and I can explain the issue or suggest a fix step by step."
        )

    if any(keyword in lower_prompt for keyword in ["price", "pricing", "cost", "quote", "supplier"]):
        return (
            f"{prefix}I can help with product and supplier questions. For pricing, use the latest quote sheet "
            "or a live sales update when exact numbers matter, and I can help compare or summarize the options."
        )

    if any(keyword in lower_prompt for keyword in ["shipping", "delivery", "lead time"]):
        return (
            f"{prefix}Shipping timelines depend on the supplier, destination, stock status, and carrier. "
            "Share those details and I can help estimate the moving parts or draft a clear update."
        )

    if system_prompt:
        return f"{prefix}{system_prompt}\n\n{prompt}"

    return (
        f"{prefix}I can help with general questions now, not only supplier topics. Ask me to explain a concept, "
        "compare options, summarize a document, draft text, debug code, or break a topic into simple steps."
    )
