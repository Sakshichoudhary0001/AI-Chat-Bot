from app.services.llm_service import generate_chat_response


def run_agent_workflow(prompt: str, history: list[dict], context: str = "", system_prompt: str = "") -> str:
    return generate_chat_response(prompt, history, system_prompt=system_prompt, context=context)
