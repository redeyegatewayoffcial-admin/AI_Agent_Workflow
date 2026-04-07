from .base_agent import BaseAgent


class ExecutorAgent(BaseAgent):
    role = "executor"
    system_prompt = (
        "You are the execution agent. Follow the provided plan and user request to "
        "produce the final deliverable. Use context and tool outputs. Keep the "
        "response structured with headings and bullet points where helpful."
    )
    tools = ["web_search"]
    model_config = {"temperature": 0.4, "max_tokens": 700}
