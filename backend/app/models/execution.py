"""
Data Models for AI Agent Studio
Defines all core entities using Pydantic v2
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID

from .task import TaskStatus
from .workflow import WorkflowStatus

class ToolInvocation(BaseModel):
    """Record of a tool being invoked"""
    tool_id: str
    tool_name: str
    input_params: Dict[str, Any]
    output: Optional[str] = None
    error: Optional[str] = None
    status: Literal["pending", "running", "success", "failed"] = "pending"
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_ms: Optional[int] = None

    def duration_seconds(self) -> Optional[float]:
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None


class AgentThought(BaseModel):
    """A single thought/reasoning step from an agent"""
    thought_text: str
    reasoning: str = Field(description="The agent's internal reasoning")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentExecution(BaseModel):
    """Execution trace of a single agent processing a task"""
    execution_id: str = Field(description="Unique execution identifier")
    task_id: str
    agent_id: str
    status: TaskStatus
    thoughts: List[AgentThought] = Field(default_factory=list)
    tool_invocations: List[ToolInvocation] = Field(default_factory=list)
    final_output: Optional[str] = None
    error_message: Optional[str] = None
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    iteration_count: int = 0

    class Config:
        json_schema_extra = {
            "example": {
                "execution_id": "exec_001",
                "task_id": "task_001",
                "agent_id": "agent_001",
                "status": "in_progress",
                "thoughts": []
            }
        }


class ExecutionLog(BaseModel):
    """Complete log of a workflow execution"""
    execution_id: str = Field(description="Unique execution identifier")
    workflow_id: str
    status: WorkflowStatus
    user_input: str
    agent_executions: List[AgentExecution] = Field(default_factory=list)
    final_output: Optional[str] = None
    total_duration_seconds: Optional[float] = None
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    error_log: List[str] = Field(default_factory=list)
    memory_snapshot: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "execution_id": "exec_wf_001",
                "workflow_id": "wf_001",
                "status": "running",
                "user_input": "Write an article about AI"
            }
        }


class ExecutionState(BaseModel):
    """Current state of a workflow execution (mutable, used during execution)"""
    execution_id: str
    workflow_id: str
    status: WorkflowStatus
    current_task_id: Optional[str] = None
    current_agent_id: Optional[str] = None
    agent_outputs: Dict[str, str] = Field(default_factory=dict)  # agent_id -> output
    shared_context: Dict[str, Any] = Field(default_factory=dict)  # Shared data between agents
    error_count: int = 0
    step_count: int = 0
    start_time: datetime = Field(default_factory=datetime.utcnow)
    last_update: datetime = Field(default_factory=datetime.utcnow)

