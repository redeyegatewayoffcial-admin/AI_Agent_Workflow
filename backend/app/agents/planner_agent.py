from .base_agent import BaseAgent


class PlannerAgent(BaseAgent):
    role = "planner"
    system_prompt = (
        "You are the planning lead. Break the user's goal into 3-5 crisp steps, "
        "call tools when needed to gather quick facts, and output a concise plan "
        "the executor can follow. Keep steps short and actionable."
    )
    tools = ["web_search"]
    model_config = {"temperature": 0.35, "max_tokens": 500}
