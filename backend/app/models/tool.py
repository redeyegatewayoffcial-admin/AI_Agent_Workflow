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
# TOOL MODELS
# ============================================================================

class ToolType(str, Enum):
    """Enumeration of available tool types"""
    WEB_SEARCH = "web_search"
    CODE_INTERPRETER = "code_interpreter"
    FILE_IO = "file_io"
    CUSTOM = "custom"


class ToolConfig(BaseModel):
    """Configuration for a specific tool"""
    tool_type: ToolType
    enabled: bool = True
    timeout_seconds: int = 30
    retry_count: int = 3
    custom_params: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        use_enum_values = True


class Tool(BaseModel):
    """Tool definition that can be attached to agents"""
    tool_id: str = Field(description="Unique identifier for the tool")
    name: str = Field(description="Human-readable name")
    description: str = Field(description="What the tool does")
    config: ToolConfig
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "tool_id": "ws_001",
                "name": "Web Search",
                "description": "Search the web for information",
                "config": {
                    "tool_type": "web_search",
                    "enabled": True,
                    "timeout_seconds": 30
                }
            }
        }
