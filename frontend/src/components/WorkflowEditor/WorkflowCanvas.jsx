import React, { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';

function WorkflowCanvas({ workflows = [], agents = [] }) {
  const navigate = useNavigate();
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [selectedAgentIds, setSelectedAgentIds] = useState([]);
  const [error, setError] = useState(null);
  const [busyId, setBusyId] = useState(null);

  const agentOptions = useMemo(
    () => agents.map((a) => ({ id: a.agent_id, label: a.name || a.agent_id })),
    [agents]
  );

  const createWorkflow = async (e) => {
    e.preventDefault();
    setError(null);
    setBusyId('create');
    try {
      await api.createWorkflow({
        name,
        description,
        agents: selectedAgentIds,
        tasks: [],
        config: {}
      });
      setName('');
      setDescription('');
      setSelectedAgentIds([]);
      window.location.reload();
    } catch (err) {
      setError(err.message || String(err));
    } finally {
      setBusyId(null);
    }
  };

  const executeWorkflow = async (workflowId) => {
    setError(null);
    setBusyId(workflowId);
    try {
      const data = await api.executeWorkflow(workflowId, { user_input: 'Run' });
      if (!data.execution_id) throw new Error('Missing execution_id in response');
      navigate(`/executions/${data.execution_id}`);
    } catch (err) {
      setError(err.message || String(err));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Workflows</p>
          <h2 className="panel-title">Create & run a workflow</h2>
        </div>
      </div>

      <form onSubmit={createWorkflow} className="form-grid">
        <label className="field">
          <span>Name</span>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Research + Draft"
            required
          />
        </label>
        <label className="field">
          <span>Description</span>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="What does this workflow do?"
            rows={3}
          />
        </label>

        <label className="field">
          <span>Agents (multi-select)</span>
          <select
            multiple
            value={selectedAgentIds}
            onChange={(e) =>
              setSelectedAgentIds(Array.from(e.target.selectedOptions).map((o) => o.value))
            }
          >
            {agentOptions.map((o) => (
              <option key={o.id} value={o.id}>
                {o.label}
              </option>
            ))}
          </select>
        </label>

        <button type="submit" disabled={busyId === 'create'} className="primary-button">
          {busyId === 'create' ? 'Creating...' : 'Create Workflow'}
        </button>
        {error && <div className="error-text">{error}</div>}
      </form>

      <div className="list-block">
        <div className="list-block-header">Existing workflows</div>
        {workflows.length === 0 ? (
          <div className="muted">No workflows yet.</div>
        ) : (
          <ul className="list">
            {workflows.map((w) => (
              <li key={w.workflow_id} className="list-item">
                <div>
                  <div className="item-title">{w.name || w.workflow_id}</div>
                  {w.description ? <div className="muted">{w.description}</div> : null}
                </div>
                <button
                  onClick={() => executeWorkflow(w.workflow_id)}
                  disabled={busyId === w.workflow_id}
                  className="ghost-button"
                >
                  {busyId === w.workflow_id ? 'Starting...' : 'Execute'}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default WorkflowCanvas;
