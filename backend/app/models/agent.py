"""
Data Models for AI Agent Studio
Defines all core entities using Pydantic v2
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from pydantic.config import ConfigDict
from datetime import datetime
from uuid import UUID

# ============================================================================
# AGENT MODELS
# ============================================================================

class ModelConfig(BaseModel):
    """LLM model configuration"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "provider": "openai",
                "model_name": "gpt-4",
                "temperature": 0.7,
                "max_tokens": 2000,
            }
        },
    )

    provider: Literal["openai", "anthropic", "cohere", "custom"] = "openai"
    model_name: str = Field(description="Model identifier (e.g., 'gpt-4', 'claude-3-opus')")
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)
    max_tokens: int = Field(default=2000, ge=100, le=8000)
    top_p: float = Field(default=1.0, ge=0.0, le=1.0)


class AgentRole(str, Enum):
    """Predefined agent roles"""
    PLANNER = "planner"
    EXECUTOR = "executor"
    CRITIC = "critic"
    RESEARCHER = "researcher"
    WRITER = "writer"
    ANALYST = "analyst"
    CUSTOM = "custom"


class AgentConfig(BaseModel):
    """Configuration for an agent"""
    role: AgentRole
    system_prompt: str = Field(description="System instructions for the agent")
    model_config: ModelConfig
    attached_tools: List[str] = Field(default_factory=list, description="Tool IDs")
    max_iterations: int = Field(default=5, ge=1, le=20)
    enable_memory: bool = True
    memory_type: Literal["scratchpad", "vector", "hybrid"] = "hybrid"

    class Config:
        use_enum_values = True


class Agent(BaseModel):
    """An autonomous AI agent"""
    agent_id: str = Field(description="Unique identifier")
    name: str = Field(description="Human-readable name")
    description: str = Field(description="What this agent does")
    config: AgentConfig
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "agent_id": "agent_001",
                "name": "Research Specialist",
                "description": "Researches topics using web search",
                "config": {
                    "role": "researcher",
                    "system_prompt": "You are a research specialist...",
                    "model_config": {
                        "provider": "openai",
                        "model_name": "gpt-4"
                    },
                    "attached_tools": ["ws_001"]
                }
            }
        }
