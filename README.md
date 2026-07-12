# MultiAgentAI

A production-ready, full-stack AI agent application featuring multi-agent orchestration, Retrieval-Augmented Generation (RAG), and tool calling — built with FastAPI, Next.js, and LangGraph.

![Architecture](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat&logo=fastapi)
![Frontend](https://img.shields.io/badge/Frontend-Next.js%2014-black?style=flat&logo=next.js)
![LLM](https://img.shields.io/badge/LLM-OpenAI%20%7C%20Anthropic%20%7C%20Gemini-412991?style=flat)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker)

---

## Features

- **Multi-Agent Orchestration** — LangGraph-powered state machine that routes queries through specialized agents (Router → Tool Agent → Research Agent → Summarizer)
- **RAG Pipeline** — Upload PDF, DOCX, or TXT files; the system chunks, embeds, and stores them in ChromaDB for semantic retrieval
- **Tool Calling** — Agents can use a Calculator, Web Search, and Document Retriever during reasoning
- **Multi-LLM Support** — Switch between OpenAI GPT-4, Anthropic Claude, and Google Gemini at runtime
- **Conversation Memory** — Short-term windowed memory per session with optional long-term vector storage
- **Agent Debug Panel** — Visualize each agent's reasoning steps, tool calls, and observations in real time
- **REST API with Auto Docs** — FastAPI backend with Swagger UI at `/docs`
- **Dockerized** — One-command startup with Docker Compose

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, React 18, TypeScript, Tailwind CSS, TanStack Query |
| Backend | FastAPI, Python 3.11, Pydantic v2, Uvicorn |
| Orchestration | LangGraph, LangChain |
| Vector DB | ChromaDB |
| LLM Providers | OpenAI, Anthropic, Google Gemini |
| Containerization | Docker, Docker Compose |
| Caching (optional) | Redis |

---

## Project Structure

```
Full_Stack_AI_Agent/
├── backend/
│   └── app/
│       ├── agents/          # Orchestrator, Research, Tool, Summarizer agents
│       ├── api/routes/      # Chat, Upload, Agents, Models, Health endpoints
│       ├── core/            # LLM factory, prompt templates, exceptions
│       ├── models/          # Pydantic data models
│       ├── services/        # RAG, Memory, Vector, Embedding services
│       ├── tools/           # Calculator, Web Search, Document Retriever
│       └── utils/           # Logger, text processing
├── frontend/
│   └── src/
│       ├── app/             # Next.js app router
│       └── components/      # Chat, Sidebar, FileUpload, AgentDebugPanel
├── docker-compose.yml
└── ARCHITECTURE.md
```

---

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- An API key from one of: [OpenAI](https://platform.openai.com/api-keys), [Anthropic](https://console.anthropic.com/), or [Google AI](https://makersuite.google.com/)

### 1. Clone the repository

```bash
git clone https://github.com/your-username/full-stack-ai-agent.git
cd full-stack-ai-agent
```

### 2. Configure environment variables

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` and add your API key:

```env
OPENAI_API_KEY=sk-proj-your-key-here
```

### 3. Start the application

```bash
docker-compose up --build
```

First build takes 5–10 minutes. Subsequent starts take under a minute.

### 4. Open in browser

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Health Check | http://localhost:8000/api/health |

---

## Usage

### Chat
Type any message. The system automatically routes it through the appropriate agents.

### Tool Calling
Enable **Tools** in the sidebar. Ask things like:
- `"Calculate 1250 * 0.15"`
- `"Search for the latest news on AI agents"`

### Document Q&A (RAG)
1. Upload a `.pdf`, `.txt`, or `.docx` file in the sidebar
2. Enable **RAG** mode
3. Ask questions about the document

### Debug Mode
Enable **Debug Mode** in the sidebar to see each agent's reasoning steps, tool calls, and intermediate outputs in real time.

### Model Switching
Select your preferred LLM provider and model from the sidebar without restarting.

---

## Architecture Overview

The agent workflow is a directed state machine built with LangGraph:

```
User Query
    │
    ▼
 Router ──────────────────────┐
    │                         │
    ▼ (tool query)            ▼ (direct)
Tool Agent              Finalize Response
    │
    ▼
Research Agent
    │
    ▼ (long output)
Summarizer Agent
    │
    ▼
Finalize Response
```

See [ARCHITECTURE.md](./docs/ARCHITECTURE.md) for a full breakdown of design patterns, data flow, and scaling strategies.

---

## API Reference

### POST `/api/chat`
Send a message to the agent.

```json
{
  "message": "Calculate 25 * 4",
  "session_id": "abc123",
  "use_tools": true,
  "use_rag": false,
  "provider": "openai",
  "model": "gpt-4-turbo-preview"
}
```

### POST `/api/upload`
Upload a document for RAG. Accepts `multipart/form-data` with a `file` field.

### GET `/api/agents`
Returns metadata about all available agents.

### GET `/api/models`
Returns supported LLM providers and models.

### GET `/api/health`
Returns system health status.

Full interactive docs at **http://localhost:8000/docs** when running.

---

## Configuration

All configuration is via environment variables in `backend/.env`:

| Variable | Description | Default |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI API key | — |
| `ANTHROPIC_API_KEY` | Anthropic API key | — |
| `GOOGLE_API_KEY` | Google Gemini API key | — |
| `DEFAULT_LLM_PROVIDER` | Default LLM provider | `openai` |
| `DEFAULT_MODEL` | Default model name | `gpt-4-turbo-preview` |
| `MAX_AGENT_ITERATIONS` | Max reasoning steps per query | `10` |
| `MEMORY_WINDOW_SIZE` | Messages kept in short-term memory | `10` |
| `MAX_UPLOAD_SIZE` | Max file upload size (bytes) | `10485760` (10MB) |

---

## Deployment

The application is fully containerized and deployable to any major cloud provider. See [DEPLOYMENT.md](./docs/DEPLOYMENT.md) for guides covering:

- AWS ECS / App Runner
- Google Cloud Run
- Azure Container Instances
- Render
- Vercel (frontend only)

---

## Local Development (without Docker)

**Backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python -m app.main
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

---

## Contributing

Pull requests are welcome. For major changes, open an issue first to discuss what you'd like to change.

---

## License

[MIT](LICENSE)
