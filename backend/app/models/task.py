"""
Data Models for AI Agent Studio
Defines all core entities using Pydantic v2
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID

# ============================================================================
# TASK MODELS
# ============================================================================

class TaskStatus(str, Enum):
    """Task execution status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class TaskInput(BaseModel):
    """Input provided to a task"""
    user_input: str = Field(description="Initial user prompt or task description")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context")
    variables: Dict[str, Any] = Field(default_factory=dict, description="Template variables")


class Task(BaseModel):
    """A unit of work in a workflow"""
    task_id: str = Field(description="Unique identifier")
    name: str = Field(description="Task name")
    agent_id: str = Field(description="Agent responsible for this task")
    description: str = Field(description="Task description")
    input_schema: TaskInput
    expected_output: str = Field(description="Description of expected output")
    depends_on: List[str] = Field(default_factory=list, description="Upstream task IDs")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "task_001",
                "name": "Research Topic",
                "agent_id": "agent_001",
                "description": "Research and gather information",
                "input_schema": {"user_input": "Quantum computing"},
                "expected_output": "Comprehensive research findings"
            }
        }
