"""
FastAPI entrypoint for AI Agent Studio (MVP).
Wires LangGraph orchestrator, three default agents, one tool, and WebSocket streaming.
"""

import os
import asyncio
import uuid
from datetime import datetime
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.orchestrator import AIAgentOrchestrator
from app.services.llm_service import LLMService
from app.tools.tool_executor import ToolExecutor
from app.memory.scratchpad import ScratchpadMemory
from app.agents.planner_agent import PlannerAgent
from app.agents.executor_agent import ExecutorAgent
from app.agents.critic_agent import CriticAgent


# ============================================================================
# GLOBAL STATE
# ============================================================================


class AppState:
    def __init__(self):
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.workflows: Dict[str, Dict[str, Any]] = {}
        self.executions: Dict[str, Dict[str, Any]] = {}
        self.websocket_connections: Dict[str, List[WebSocket]] = {}


app_state = AppState()
llm_service = LLMService()
tool_executor = ToolExecutor()
memory_manager = ScratchpadMemory()
orchestrator = AIAgentOrchestrator(llm_service, tool_executor, memory_manager)


# ============================================================================
# HELPERS
# ============================================================================


def _default_agent_configs() -> Dict[str, Dict[str, Any]]:
    """Seed planner, executor, critic with improved prompts."""
    configs = {}
    for cls in (PlannerAgent, ExecutorAgent, CriticAgent):
        agent_id = f"{cls.role}_agent"
        configs[agent_id] = {
            "agent_id": agent_id,
            "name": cls.role.title(),
            "description": f"{cls.role.title()} agent",
            "config": cls.to_config(),
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True,
        }
    return configs


def _default_tasks(agent_ids: List[str]) -> List[Dict[str, Any]]:
    """Create a simple linear chain planner -> executor -> critic."""
    tasks = []
    depends: List[str] = []
    roles = ("planner", "executor", "critic")
    for idx, role in enumerate(roles):
        agent_id = next((a for a in agent_ids if a.startswith(role)), None)
        if not agent_id:
            continue
        task_id = f"{role}_task"
        tasks.append(
            {
                "task_id": task_id,
                "agent_id": agent_id,
                "description": f"{role.title()} step for the workflow.",
                "depends_on": depends.copy(),
                "downstream": idx < len(roles) - 1,
            }
        )
        depends = [task_id]
    return tasks or [
        {"task_id": "single_task", "agent_id": agent_ids[0], "description": "Single agent run"}
    ]


def seed_defaults():
    if not app_state.agents:
        app_state.agents.update(_default_agent_configs())
    if not app_state.workflows:
        agent_ids = list(app_state.agents.keys())
        wf_id = "wf_planner_executor_critic"
        app_state.workflows[wf_id] = {
            "workflow_id": wf_id,
            "name": "Default Planner → Executor → Critic",
            "description": "Minimal end-to-end workflow",
            "agents": agent_ids,
            "tasks": _default_tasks(agent_ids),
            "config": {},
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }


def _build_runtime_workflow(workflow: Dict[str, Any]) -> Dict[str, Any]:
    """Translate stored workflow into orchestrator-friendly config."""
    agent_configs: Dict[str, Dict[str, Any]] = {}
    for agent_id in workflow.get("agents", []):
        agent = app_state.agents.get(agent_id)
        if not agent:
            continue
        cfg = agent.get("config", {})
        agent_configs[agent_id] = {
            "agent_id": agent_id,
            "name": agent.get("name"),
            "role": cfg.get("role", "assistant"),
            "tools": cfg.get("tools", []),
            "system_prompt": cfg.get("system_prompt", "You are a helpful AI."),
            "model_config": cfg.get("model_config", {"temperature": 0.3, "max_tokens": 600}),
        }

    tasks = workflow.get("tasks") or _default_tasks(list(agent_configs.keys()))
    return {"agents": agent_configs, "tasks": tasks}


async def _broadcast_event(execution_id: str, event: Dict[str, Any]):
    """Send event to all connected websockets."""
    sockets = app_state.websocket_connections.get(execution_id, [])
    dead = []
    for ws in sockets:
        try:
            await ws.send_json(event)
        except Exception:
            dead.append(ws)
    for ws in dead:
        try:
            sockets.remove(ws)
        except ValueError:
            pass


def _on_orchestrator_event(event: Dict[str, Any]):
    """LangGraph callback -> persist + fan out to websockets."""
    exec_id = event.get("execution_id")
    if not exec_id:
        return
    if exec_id in app_state.executions:
        app_state.executions[exec_id].setdefault("events", []).append(event)
    asyncio.create_task(_broadcast_event(exec_id, event))


async def _run_workflow_execution(workflow_id: str, execution_id: str, request: Dict[str, Any]):
    execution = app_state.executions[execution_id]
    execution["status"] = "running"

    try:
        workflow = app_state.workflows[workflow_id]
        runtime_cfg = _build_runtime_workflow(workflow)
        final_state = await orchestrator.execute_workflow(
            workflow_id=workflow_id,
            user_input=request.get("user_input", ""),
            workflow_config=runtime_cfg,
            context=request.get("context"),
        )

        execution.update(
            {
                "status": final_state.get("status", "completed"),
                "final_output": final_state.get("final_output"),
                "agent_executions": final_state.get("agent_executions", []),
                "shared_context": final_state.get("shared_context", {}),
                "error_log": final_state.get("error_log", []),
                "end_time": datetime.utcnow().isoformat(),
            }
        )
    except Exception as e:  # pragma: no cover - runtime safeguard
        execution["status"] = "failed"
        execution["error"] = str(e)
        await _broadcast_event(
            execution_id,
            {
                "event_type": "error_occurred",
                "execution_id": execution_id,
                "timestamp": datetime.utcnow().isoformat(),
                "data": {"error": str(e)},
            },
        )


# ============================================================================
# FASTAPI APP
# ============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_defaults()
    orchestrator.register_event_callback(_on_orchestrator_event)
    yield


app = FastAPI(title="AI Agent Studio", version="0.1.0", lifespan=lifespan)

allow_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HEALTH
# ============================================================================


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "agents_count": len(app_state.agents),
        "workflows_count": len(app_state.workflows),
        "active_executions": len(app_state.executions),
    }


# ============================================================================
# AGENTS
# ============================================================================


@app.post("/api/agents")
async def create_agent(agent_config: Dict[str, Any]):
    agent_id = f"agent_{uuid.uuid4().hex[:8]}"
    cfg = agent_config.get("config", {})
    stored = {
        "agent_id": agent_id,
        "name": agent_config.get("name") or agent_id,
        "description": agent_config.get("description", ""),
        "config": {
            "role": cfg.get("role", "assistant"),
            "system_prompt": cfg.get("system_prompt", "You are a helpful AI."),
            "model_config": cfg.get("model_config", {"temperature": 0.3, "max_tokens": 600}),
            "tools": cfg.get("tools", []),
        },
        "created_at": datetime.utcnow().isoformat(),
        "is_active": True,
    }
    app_state.agents[agent_id] = stored
    return {"status": "created", "agent": stored}


@app.get("/api/agents")
async def list_agents():
    return {"agents": list(app_state.agents.values())}


@app.get("/api/agents/{agent_id}")
async def get_agent(agent_id: str):
    agent = app_state.agents.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


# ============================================================================
# WORKFLOWS
# ============================================================================


@app.post("/api/workflows")
async def create_workflow(workflow_config: Dict[str, Any]):
    workflow_id = f"wf_{uuid.uuid4().hex[:8]}"
    agent_ids = workflow_config.get("agents") or list(app_state.agents.keys())
    tasks = workflow_config.get("tasks") or _default_tasks(agent_ids)
    workflow = {
        "workflow_id": workflow_id,
        "name": workflow_config.get("name") or workflow_id,
        "description": workflow_config.get("description", ""),
        "agents": agent_ids,
        "tasks": tasks,
        "config": workflow_config.get("config", {}),
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    app_state.workflows[workflow_id] = workflow
    return {"status": "created", "workflow": workflow}


@app.get("/api/workflows")
async def list_workflows():
    return {"workflows": list(app_state.workflows.values())}


@app.get("/api/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    workflow = app_state.workflows.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


# ============================================================================
# EXECUTION
# ============================================================================


@app.post("/api/workflows/{workflow_id}/execute")
async def execute_workflow(workflow_id: str, request_body: Dict[str, Any]):
    workflow = app_state.workflows.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    execution_id = f"exec_{uuid.uuid4().hex[:10]}"
    execution = {
        "execution_id": execution_id,
        "workflow_id": workflow_id,
        "status": "pending",
        "user_input": request_body.get("user_input", ""),
        "start_time": datetime.utcnow().isoformat(),
        "agent_executions": [],
        "events": [],
        "final_output": None,
    }
    app_state.executions[execution_id] = execution

    asyncio.create_task(_run_workflow_execution(workflow_id, execution_id, request_body))

    ws_base = os.getenv("WS_BASE_URL") or os.getenv("VITE_WS_URL") or "ws://localhost:8000"
    return {
        "status": "execution_started",
        "execution_id": execution_id,
        "ws_url": f"{ws_base}/api/executions/{execution_id}/stream",
    }


@app.get("/api/executions")
async def list_executions():
    return {"executions": list(app_state.executions.values())}


@app.get("/api/executions/{execution_id}")
async def get_execution(execution_id: str):
    execution = app_state.executions.get(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution


# ============================================================================
# WEBSOCKETS
# ============================================================================


@app.websocket("/api/executions/{execution_id}/stream")
async def websocket_execution_stream(websocket: WebSocket, execution_id: str):
    await websocket.accept()
    app_state.websocket_connections.setdefault(execution_id, []).append(websocket)
    await websocket.send_json(
        {
            "event_type": "connected",
            "execution_id": execution_id,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )

    try:
        while True:
            msg = await websocket.receive_text()
            if msg == "close":
                break
    except Exception:
        pass
    finally:
        try:
            app_state.websocket_connections[execution_id].remove(websocket)
        except (KeyError, ValueError):
            pass


# ============================================================================
# RUNNER
# ============================================================================


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", "8000")),
        reload=True,
        log_level="info",
    )
