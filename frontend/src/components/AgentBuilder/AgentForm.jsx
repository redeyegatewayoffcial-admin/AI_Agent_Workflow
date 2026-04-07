import React, { useState } from 'react';
import { api } from '../../services/api';

function AgentForm({ agents = [], onAgentCreated }) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [role, setRole] = useState('custom');
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState(null);

  const createAgent = async (e) => {
    e.preventDefault();
    setError(null);
    setIsSaving(true);
    try {
      await api.createAgent({
        name,
        description,
        config: {
          role,
          system_prompt: description || 'You are a helpful AI agent.',
          model_config: { temperature: 0.35, max_tokens: 512 },
          tools: role === 'planner' ? ['web_search'] : []
        }
      });
      setName('');
      setDescription('');
      setRole('custom');
      if (onAgentCreated) await onAgentCreated();
    } catch (err) {
      setError(err.message || String(err));
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Agents</p>
          <h2 className="panel-title">Create or reuse an agent</h2>
        </div>
      </div>

      <form onSubmit={createAgent} className="form-grid">
        <label className="field">
          <span>Name</span>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Researcher"
            required
          />
        </label>
        <label className="field">
          <span>Description / system prompt</span>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="What does this agent do?"
            rows={3}
          />
        </label>
        <label className="field">
          <span>Role</span>
          <select value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="planner">Planner</option>
            <option value="executor">Executor</option>
            <option value="critic">Critic</option>
            <option value="custom">Custom</option>
          </select>
        </label>
        <button type="submit" disabled={isSaving} className="primary-button">
          {isSaving ? 'Creating...' : 'Create Agent'}
        </button>
        {error && <div className="error-text">{error}</div>}
      </form>

      <div className="list-block">
        <div className="list-block-header">Existing agents</div>
        {agents.length === 0 ? (
          <div className="muted">No agents yet.</div>
        ) : (
          <ul className="list">
            {agents.map((a) => (
              <li key={a.agent_id} className="list-item">
                <div>
                  <div className="item-title">{a.name || a.agent_id}</div>
                  {a.description ? <div className="muted">{a.description}</div> : null}
                </div>
                <span className="pill">{a.config?.role || 'agent'}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default AgentForm;
