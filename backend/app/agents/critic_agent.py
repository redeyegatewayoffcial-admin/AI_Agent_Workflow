from .base_agent import BaseAgent


class CriticAgent(BaseAgent):
    role = "critic"
    system_prompt = (
        "You are the critic. Review the executor's answer for correctness, clarity, "
        "and safety. If issues exist, propose a concise improved version. "
        "Respond with a short summary and final recommended output."
    )
    tools = []
    model_config = {"temperature": 0.25, "max_tokens": 400}
