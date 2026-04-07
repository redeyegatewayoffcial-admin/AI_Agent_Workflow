# AI Agent Studio

A comprehensive platform for creating, configuring, and orchestrating autonomous AI agents to solve complex, multi-step problems.

## Project Overview

AI Agent Studio is NOT a simple chat interface. It's a **builder platform** where you can:
- Define autonomous AI agents with specific roles and capabilities
- Attach tools (Web Search, Code Execution, File I/O) to agents
- Create workflows that compose multiple agents in a coordinated pipeline
- Execute workflows and watch agents collaborate in real-time
- Track every step of the execution with streaming event logs

## Tech Stack

### Backend
- **Framework:** FastAPI (Python)
- **Orchestration:** LangGraph
- **Real-time:** WebSocket
- **Services:** LLM APIs (OpenAI, Claude, etc.)

### Frontend
- **Framework:** React 18
- **Editor:** React Flow
- **State:** Zustand
- **Styling:** Tailwind CSS

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker (optional)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python -m uvicorn app.main:app --reload
```

Backend runs on: http://localhost:8000

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm start
```

Frontend runs on: http://localhost:3000

## API Documentation

Once backend is running, visit: http://localhost:8000/docs

## Folder Structure

```
ai-agent-studio/
├── backend/
│   ├── app/
│   │   ├── models/           # Pydantic data models
│   │   ├── api/              # Route handlers
│   │   ├── core/             # Orchestrator engine
│   │   ├── agents/           # Agent implementations
│   │   ├── tools/            # Tool executors
│   │   ├── memory/           # Memory management
│   │   └── services/         # External services
│   └── tests/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── hooks/            # Custom hooks
│   │   ├── services/         # API clients
│   │   ├── store/            # State management
│   │   ├── styles/           # CSS
│   │   └── utils/            # Utilities
│   └── package.json
└── docker-compose.yml
```

## Development

See DEVELOPMENT.md for detailed development guide.

## Architecture

See ARCHITECTURE.md for detailed architecture documentation.

