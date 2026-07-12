# Complete Setup Guide

This guide will walk you through setting up MultiAgentAI from scratch.

## Prerequisites

### Required Software

1. **Python 3.11 or higher**
   ```bash
   python --version  # Should be 3.11+
   ```

2. **Node.js 20 or higher**
   ```bash
   node --version  # Should be 20+
   npm --version
   ```

3. **Git**
   ```bash
   git --version
   ```

4. **Docker & Docker Compose** (Optional, for containerized deployment)
   ```bash
   docker --version
   docker-compose --version
   ```

### Required API Keys

You need at least ONE of the following:

- **OpenAI API Key**: https://platform.openai.com/api-keys
- **Anthropic API Key**: https://console.anthropic.com/
- **Google AI API Key**: https://makersuite.google.com/app/apikey

## Step-by-Step Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd MultiAgentAI
```

### 2. Backend Setup

#### 2.1 Create Virtual Environment

**On macOS/Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

#### 2.2 Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- FastAPI and Uvicorn
- LangChain and LangGraph
- OpenAI, Anthropic, and Google AI SDKs
- ChromaDB for vector storage
- Pydantic for validation
- And more...

#### 2.3 Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
# Add at least one API key
OPENAI_API_KEY=sk-proj-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...

# Optional: Configure defaults
DEFAULT_LLM_PROVIDER=openai
DEFAULT_MODEL=gpt-4-turbo-preview
DEFAULT_TEMPERATURE=0.7

# Optional: Enable LangSmith tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=multiagentai
```

#### 2.4 Create Data Directories

```bash
mkdir -p data/chroma data/uploads
```

#### 2.5 Test Backend

```bash
python -m app.main
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit http://localhost:8000/docs to see the API documentation.

### 3. Frontend Setup

Open a new terminal (keep backend running).

#### 3.1 Install Dependencies

```bash
cd frontend
npm install
```

This will install:
- Next.js 14
- React 18
- TanStack Query (React Query)
- Tailwind CSS
- TypeScript
- And more...

#### 3.2 Configure Environment

```bash
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
```

#### 3.3 Test Frontend

```bash
npm run dev
```

You should see:
```
  ▲ Next.js 14.1.0
  - Local:        http://localhost:3000
  - Ready in 2.3s
```

Visit http://localhost:3000

### 4. Verify Installation

#### 4.1 Check Backend Health

```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

#### 4.2 Check Detailed Health

```bash
curl http://localhost:8000/api/health/detailed
```

Should show configured LLM providers and vector DB status.

#### 4.3 Test Chat Endpoint

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, who are you?",
    "llm_provider": "openai",
    "use_tools": false
  }'
```

#### 4.4 Test Frontend

1. Open http://localhost:3000
2. You should see the chat interface
3. Try sending a message
4. Check that you get a response

## Docker Setup (Alternative)

If you prefer using Docker:

### 1. Configure Environment

```bash
# Backend
cp backend/.env.example backend/.env
# Edit backend/.env and add your API keys
```

### 2. Build and Run

```bash
docker-compose up --build
```

This will:
- Build backend and frontend images
- Start all services
- Expose frontend on http://localhost:3000
- Expose backend on http://localhost:8000

### 3. Stop Services

```bash
docker-compose down
```

## Troubleshooting

### Backend Issues

#### Issue: "ModuleNotFoundError"

**Solution**: Make sure you're in the virtual environment and dependencies are installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

#### Issue: "API key not configured"

**Solution**: Check your `.env` file has the correct API keys:
```bash
cat .env | grep API_KEY
```

#### Issue: "Port 8000 already in use"

**Solution**: Kill the process using port 8000:
```bash
# On macOS/Linux
lsof -ti:8000 | xargs kill -9

# On Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

#### Issue: ChromaDB errors

**Solution**: Delete and recreate the ChromaDB directory:
```bash
rm -rf data/chroma
mkdir -p data/chroma
```

### Frontend Issues

#### Issue: "Module not found"

**Solution**: Delete node_modules and reinstall:
```bash
rm -rf node_modules package-lock.json
npm install
```

#### Issue: "Port 3000 already in use"

**Solution**: Use a different port:
```bash
PORT=3001 npm run dev
```

#### Issue: "Failed to fetch" errors

**Solution**: Check that:
1. Backend is running on port 8000
2. `.env.local` has correct API URL
3. CORS is configured correctly in backend

### Docker Issues

#### Issue: "Cannot connect to Docker daemon"

**Solution**: Make sure Docker Desktop is running.

#### Issue: Build fails

**Solution**: Clear Docker cache:
```bash
docker-compose down
docker system prune -a
docker-compose up --build
```

## Testing the Application

### 1. Basic Chat

1. Open http://localhost:3000
2. Type: "Hello, introduce yourself"
3. You should get a response from the AI

### 2. Calculator Tool

1. Enable "Tools" in the sidebar
2. Type: "Calculate 25 * 4 + 10"
3. The tool agent should use the calculator

### 3. Document Upload & RAG

1. Click the "Upload" tab in sidebar
2. Upload a text file or PDF
3. Wait for "Upload successful"
4. Enable "RAG" in settings
5. Ask a question about the document
6. The AI should retrieve relevant information

### 4. Debug Mode

1. Enable "Debug Mode" in sidebar
2. Send a message
3. You should see the agent reasoning steps on the right panel

### 5. Model Switching

1. In the sidebar, select a different LLM provider
2. Send a message
3. The response should come from the selected provider

## Next Steps

### Customize the Application

1. **Add New Tools**: Create new tool classes in `backend/app/tools/`
2. **Add New Agents**: Create new agent classes in `backend/app/agents/`
3. **Modify Prompts**: Edit `backend/app/core/prompt_templates.py`
4. **Customize UI**: Modify components in `frontend/src/components/`

### Deploy to Production

See the deployment section in README.md for:
- Docker deployment
- Cloud deployment (AWS, GCP, Azure)
- Environment configuration
- Monitoring setup

### Integrate Real APIs

Replace mock implementations:
- **Web Search**: Integrate SerpAPI or Google Custom Search
- **More Tools**: Add weather, email, calendar, etc.
- **Authentication**: Add user authentication
- **Database**: Replace in-memory storage with PostgreSQL

## Getting Help

### Documentation

- **README.md**: Project overview and features
- **ARCHITECTURE.md**: Detailed architecture documentation
- **API Docs**: http://localhost:8000/docs (when backend is running)

### Common Commands

```bash
# Backend
cd backend
source venv/bin/activate
python -m app.main

# Frontend
cd frontend
npm run dev

# Docker
docker-compose up --build
docker-compose logs -f
docker-compose down

# Testing
cd backend
pytest

cd frontend
npm test
```

### Resources

- **LangChain Docs**: https://python.langchain.com/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Next.js Docs**: https://nextjs.org/docs

## Success Checklist

- [ ] Backend starts without errors
- [ ] Frontend loads at http://localhost:3000
- [ ] Health check returns "healthy"
- [ ] Can send chat messages and get responses
- [ ] Can upload documents
- [ ] Tools work (calculator, search)
- [ ] Debug mode shows agent steps
- [ ] Can switch between LLM providers

If all items are checked, you're ready to go! 🎉

## Portfolio Tips

When showcasing this project:

1. **Demo Video**: Record a 2-3 minute demo showing key features
2. **Live Demo**: Deploy to a cloud platform for live access
3. **Code Walkthrough**: Prepare to explain key architectural decisions
4. **Metrics**: Show performance metrics (response time, token usage)
5. **Customization**: Add a unique feature that showcases your skills

Good luck with your portfolio! 🚀
