"""
Core Orchestration Engine using LangGraph
Manages multi-agent workflow execution with state management
"""

from typing import Any, Dict, List, Optional, TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
try:
    # Some langgraph versions don't ship `langgraph.types.Command`.
    from langgraph.types import Command  # type: ignore
except Exception:  # pragma: no cover
    Command = None  # type: ignore
import json
from datetime import datetime
import uuid


# ============================================================================
# STATE DEFINITIONS (TypedDict for LangGraph)
# ============================================================================

class AgentThoughtState(TypedDict, total=False):
    """State for agent thinking/reasoning"""
    thought_text: str
    reasoning: str
    timestamp: str


class ToolInvocationState(TypedDict, total=False):
    """State for tool invocation"""
    tool_id: str
    tool_name: str
    input_params: Dict[str, Any]
    output: Optional[str]
    error: Optional[str]
    status: str


class AgentMessageState(TypedDict, total=False):
    """State for agent message in the workflow"""
    agent_id: str
    agent_name: str
    role: str
    tools: List[str]
    system_prompt: str
    messages: List[Dict[str, Any]]


class WorkflowExecutionState(TypedDict, total=False):
    """Central state for entire workflow execution"""
    # Metadata
    execution_id: str
    workflow_id: str
    status: str  # "running", "completed", "failed", "paused"
    
    # Execution flow
    current_agent_id: Optional[str]
    current_task_id: Optional[str]
    step_count: int
    error_count: int
    
    # Agent outputs & context
    agent_outputs: Dict[str, str]  # agent_id -> final output
    agent_executions: List[Dict[str, Any]]  # Detailed execution logs
    shared_context: Dict[str, Any]  # Shared between agents
    
    # User input
    user_input: str
    
    # Timeline & metadata
    start_time: str
    last_update: str
    events: List[Dict[str, Any]]  # Event stream
    
    # Final output
    final_output: Optional[str]
    error_log: List[str]
    
    # Agent registry
    agents: Dict[str, AgentMessageState]  # agent_id -> config


# ============================================================================
# ORCHESTRATOR ENGINE
# ============================================================================

class AIAgentOrchestrator:
    """
    LangGraph-based orchestrator for multi-agent workflows.
    Manages state, execution flow, and event streaming.
    """
    
    def __init__(self, llm_service=None, tool_executor=None, memory_manager=None):
        """
        Initialize the orchestrator.
        
        Args:
            llm_service: LLM API wrapper (OpenAI, Claude, etc.)
            tool_executor: Tool execution engine
            memory_manager: Memory management system
        """
        self.llm_service = llm_service
        self.tool_executor = tool_executor
        self.memory_manager = memory_manager
        self.graph = None
        self.compiled_graph = None
        self.event_callbacks = []
        
    def register_event_callback(self, callback):
        """Register a callback for execution events (e.g., WebSocket streaming)"""
        self.event_callbacks.append(callback)
    
    def emit_event(self, event_type: str, data: Dict[str, Any], execution_id: str):
        """Emit an event to all registered callbacks"""
        event = {
            "event_type": event_type,
            "execution_id": execution_id,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data
        }
        for callback in self.event_callbacks:
            try:
                callback(event)
            except Exception as e:
                print(f"Error in event callback: {e}")
    
    def build_workflow_graph(self, workflow_config: Dict[str, Any]):
        """
        Dynamically build a LangGraph workflow from workflow configuration.
        
        Args:
            workflow_config: Workflow definition with agents and tasks
            
        Returns:
            Compiled LangGraph execution graph
        """
        # Create the state graph
        self.graph = StateGraph(WorkflowExecutionState)
        
        # Add nodes for each task (agent execution)
        agents = workflow_config.get("agents", {})
        tasks = workflow_config.get("tasks", [])
        
        for task in tasks:
            agent_id = task.get("agent_id")
            task_id = task.get("task_id")
            node_name = f"agent_{agent_id}__task_{task_id}"
            
            # Create node function for this agent
            node_fn = self._create_agent_node(
                agent_id=agent_id,
                task_id=task_id,
                agent_config=agents.get(agent_id, {}),
                task_config=task
            )
            self.graph.add_node(node_name, node_fn)
        
        # Connect nodes based on task dependencies
        for task in tasks:
            task_id = task.get("task_id")
            agent_id = task.get("agent_id")
            node_name = f"agent_{agent_id}__task_{task_id}"
            
            depends_on = task.get("depends_on", [])
            
            if not depends_on:
                # First tasks connect to START
                self.graph.add_edge(START, node_name)
            else:
                # Connect from dependent tasks
                for upstream_task_id in depends_on:
                    upstream_agent_id = self._find_agent_for_task(tasks, upstream_task_id)
                    upstream_node = f"agent_{upstream_agent_id}__task_{upstream_task_id}"
                    self.graph.add_edge(upstream_node, node_name)
        
        # Add conditional routing for error recovery
        self.graph.add_node("error_handler", self._error_handler_node)
        
        # Final aggregation node
        self.graph.add_node("finalize", self._finalize_node)
        
        # Connect last tasks to finalize
        last_tasks = [t for t in tasks if not t.get("downstream")]
        for task in last_tasks:
            agent_id = task.get("agent_id")
            task_id = task.get("task_id")
            node_name = f"agent_{agent_id}__task_{task_id}"
            self.graph.add_edge(node_name, "finalize")
        
        # Finalize connects to END
        self.graph.add_edge("finalize", END)
        
        # Compile the graph
        self.compiled_graph = self.graph.compile()
        return self.compiled_graph

    def _make_command(self, **kwargs):
        # LangGraph command shape varies by version; fall back to a dict.
        if Command is None:
            return kwargs
        try:
            return Command(**kwargs)  # type: ignore[misc]
        except Exception:
            return kwargs
    
    def _create_agent_node(self, agent_id: str, task_id: str, agent_config: Dict, task_config: Dict):
        """
        Create a node function for agent execution.
        
        Args:
            agent_id: The agent ID
            task_id: The task ID
            agent_config: Agent configuration
            task_config: Task configuration
            
        Returns:
            Async node function for LangGraph
        """
        async def agent_node(state: WorkflowExecutionState) -> Dict[str, Any]:
            execution_id = state["execution_id"]
            
            # Emit: Agent started
            self.emit_event(
                "agent_started",
                {"agent_id": agent_id, "task_id": task_id, "agent_name": agent_config.get("name", agent_id)},
                execution_id
            )
            
            # Step 1: Prepare agent input
            agent_input = self._prepare_agent_input(state, task_config)
            
            # Step 2: Get previous context from shared state
            shared_context = state.get("shared_context", {})
            
            # Step 3: Agent thinking phase (emit thoughts in real-time)
            thoughts = []
            
            # Step 4: Call LLM (with streaming)
            messages = [
                {"role": "system", "content": agent_config.get("system_prompt", "")},
                {"role": "user", "content": agent_input}
            ]
            
            # Emit: Agent is thinking
            self.emit_event(
                "agent_thinking",
                {"agent_id": agent_id, "thought": "Analyzing the task..."},
                execution_id
            )
            
            # Call the LLM service (if available)
            agent_output = ""
            if self.llm_service:
                try:
                    response = await self.llm_service.acall(
                        messages=messages,
                        temperature=agent_config.get("temperature", 0.7),
                        max_tokens=agent_config.get("max_tokens", 2000)
                    )
                    agent_output = response.get("content", "")
                    
                    # Emit: LLM response received
                    self.emit_event(
                        "agent_thinking",
                        {"agent_id": agent_id, "thought": agent_output[:200] + "..."},
                        execution_id
                    )
                except Exception as e:
                    self.emit_event(
                        "error_occurred",
                        {"agent_id": agent_id, "error": str(e)},
                        execution_id
                    )
                    state["error_count"] += 1
                    state["error_log"].append(f"Agent {agent_id}: {str(e)}")
            
            # Step 5: Tool invocation (if needed)
            tools = agent_config.get("tools", [])
            tool_results = {}
            
            if tools and self.tool_executor:
                for tool_id in tools:
                    # Emit: Tool invoked
                    self.emit_event(
                        "tool_invoked",
                        {"agent_id": agent_id, "tool_id": tool_id, "tool_name": tool_id},
                        execution_id
                    )
                    
                    try:
                        # Extract tool input from agent output (parsing)
                        tool_input = self._extract_tool_input(agent_output, tool_id)
                        
                        # Execute tool
                        result = await self.tool_executor.execute(tool_id, tool_input)
                        tool_results[tool_id] = result
                        
                        # Emit: Tool result
                        self.emit_event(
                            "tool_result",
                            {"agent_id": agent_id, "tool_id": tool_id, "result": result[:200]},
                            execution_id
                        )
                    except Exception as e:
                        self.emit_event(
                            "error_occurred",
                            {"agent_id": agent_id, "error": f"Tool {tool_id} failed: {str(e)}"},
                            execution_id
                        )
            
            # Step 6: Update state
            state["current_agent_id"] = agent_id
            state["current_task_id"] = task_id
            state["agent_outputs"][agent_id] = agent_output
            state["shared_context"].update(tool_results)
            state["step_count"] += 1
            state["last_update"] = datetime.utcnow().isoformat()
            
            # Log agent execution
            state["agent_executions"].append({
                "agent_id": agent_id,
                "task_id": task_id,
                "output": agent_output,
                "tools_used": tools,
                "tool_results": tool_results,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Emit: Agent completed
            self.emit_event(
                "agent_completed",
                {"agent_id": agent_id, "task_id": task_id, "output_length": len(agent_output)},
                execution_id
            )
            
            return state
        
        return agent_node
    
    def _error_handler_node(self, state: WorkflowExecutionState):
        """Handle errors and decide recovery strategy"""
        if state["error_count"] > 0:
            # Emit error and potentially retry
            pass
        return self._make_command(goto=END)
    
    def _finalize_node(self, state: WorkflowExecutionState) -> Dict[str, Any]:
        """Finalize execution and aggregate outputs"""
        # Combine all agent outputs into final output
        final_output = "\n".join([
            f"[{agent_id}]\n{output}"
            for agent_id, output in state["agent_outputs"].items()
        ])
        
        state["final_output"] = final_output
        state["status"] = "completed" if state["error_count"] == 0 else "failed"
        
        self.emit_event(
            "workflow_completed",
            {"status": state["status"], "final_output": final_output[:500]},
            state["execution_id"]
        )
        
        return state
    
    def _prepare_agent_input(self, state: WorkflowExecutionState, task_config: Dict) -> str:
        """Prepare input for agent from state and task config"""
        user_input = state.get("user_input", "")
        task_description = task_config.get("description", "")
        
        # Include relevant context from previous agents
        context_summary = self._build_context_summary(state)
        
        agent_input = f"""Task: {task_description}

User Request: {user_input}

Context from Previous Steps:
{context_summary}

Please complete this task and provide a clear, structured output."""
        
        return agent_input
    
    def _build_context_summary(self, state: WorkflowExecutionState) -> str:
        """Build a summary of context from previous agent outputs"""
        if not state["agent_executions"]:
            return "No previous context available."
        
        summary = ""
        for exec_log in state["agent_executions"]:
            agent_id = exec_log.get("agent_id")
            output = exec_log.get("output", "")
            summary += f"\n- Agent {agent_id}: {output[:200]}..."
        
        return summary
    
    def _extract_tool_input(self, agent_output: str, tool_id: str) -> Dict[str, Any]:
        """Extract tool input from agent's reasoning (mock implementation)"""
        # In production, this would parse structured output from the agent
        return {"query": agent_output[:100]}
    
    def _find_agent_for_task(self, tasks: List[Dict], task_id: str) -> str:
        """Find which agent is responsible for a task"""
        for task in tasks:
            if task.get("task_id") == task_id:
                return task.get("agent_id", "unknown")
        return "unknown"
    
    async def execute_workflow(
        self,
        workflow_id: str,
        user_input: str,
        workflow_config: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a workflow end-to-end.
        
        Args:
            workflow_id: ID of workflow to execute
            user_input: User's input/prompt
            workflow_config: Workflow configuration
            context: Optional initial context
            
        Returns:
            ExecutionLog with full trace
        """
        # Build execution ID
        execution_id = f"exec_{uuid.uuid4().hex[:12]}"
        
        # Build the graph
        graph = self.build_workflow_graph(workflow_config)
        
        # Initialize execution state
        initial_state: WorkflowExecutionState = {
            "execution_id": execution_id,
            "workflow_id": workflow_id,
            "status": "running",
            "current_agent_id": None,
            "current_task_id": None,
            "step_count": 0,
            "error_count": 0,
            "agent_outputs": {},
            "agent_executions": [],
            "shared_context": context or {},
            "user_input": user_input,
            "start_time": datetime.utcnow().isoformat(),
            "last_update": datetime.utcnow().isoformat(),
            "events": [],
            "final_output": None,
            "error_log": [],
            "agents": workflow_config.get("agents", {})
        }
        
        # Run the graph
        try:
            final_state = await graph.ainvoke(initial_state)
            return final_state
        except Exception as e:
            initial_state["status"] = "failed"
            initial_state["error_log"].append(str(e))
            return initial_state
