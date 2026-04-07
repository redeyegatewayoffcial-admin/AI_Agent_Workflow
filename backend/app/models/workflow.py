"""
Data Models for AI Agent Studio
Defines all core entities using Pydantic v2
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID

from .task import Task

# ============================================================================
# WORKFLOW MODELS
# ============================================================================

class WorkflowStatus(str, Enum):
    """Workflow execution status"""
    DRAFT = "draft"
    ACTIVE = "active"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class WorkflowConfig(BaseModel):
    """Configuration for a workflow"""
    max_iterations: int = Field(default=10)
    timeout_seconds: int = Field(default=3600)
    enable_logging: bool = True
    enable_memory_persistence: bool = False
    self_correction_enabled: bool = True


class Workflow(BaseModel):
    """A composition of agents and tasks"""
    workflow_id: str = Field(description="Unique identifier")
    name: str = Field(description="Workflow name")
    description: str = Field(description="What this workflow accomplishes")
    agents: List[str] = Field(description="Agent IDs in this workflow")
    tasks: List[Task] = Field(description="Tasks in execution order")
    config: WorkflowConfig = Field(default_factory=WorkflowConfig)
    status: WorkflowStatus = Field(default=WorkflowStatus.DRAFT)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    owner: Optional[str] = Field(None, description="User ID of the creator")

    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "workflow_id": "wf_001",
                "name": "Research & Write",
                "description": "Research a topic then write an article",
                "agents": ["agent_001", "agent_002"],
                "tasks": [],
                "config": {"max_iterations": 10},
                "status": "draft"
            }
        }

