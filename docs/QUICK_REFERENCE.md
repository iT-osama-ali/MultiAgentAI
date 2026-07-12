# Quick Reference Guide

## Project Commands

### Backend

```bash
# Start development server
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python -m app.main

# Run tests
pytest

# Install new package
pip install package-name
pip freeze > requirements.txt

# Format code
black app/
isort app/
```

### Frontend

```bash
# Start development server
cd frontend
npm run dev

# Build for production
npm run build
npm start

# Install new package
npm install package-name

# Lint
npm run lint
```

### Docker

```bash
# Build and start
docker-compose up --build

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild specific service
docker-compose build backend
docker-compose up -d backend
```

## API Endpoints Quick Reference

### Chat
- `POST /api/chat` - Send message
- `GET /api/chat/history/{session_id}` - Get history
- `DELETE /api/chat/history/{session_id}` - Clear history

### Upload
- `POST /api/upload` - Upload document
- `POST /api/search` - Search documents
- `DELETE /api/documents/{id}` - Delete document

### Models
- `GET /api/models` - List models
- `GET /api/models/providers` - List providers

### Agents
- `GET /api/agents` - List agents
- `GET /api/agents/tools` - List tools

### Health
- `GET /api/health` - Health check
- `GET /api/health/detailed` - Detailed status

## File Structure Quick Map

```
backend/app/
├── agents/          → Agent implementations
├── api/routes/      → API endpoints
├── core/            → Core utilities (LLM factory, prompts)
├── services/        → Business logic
├── tools/           → Agent tools
├── models/          → Pydantic models
└── utils/           → Helper functions

frontend/src/
├── app/             → Next.js pages
├── components/      → React components
│   ├── chat/        → Chat UI
│   ├── upload/      → File upload
│   ├── agent/       → Agent debug
│   └── ui/          → UI components
└── lib/             → API client, types
```

## Key Files to Modify

### Adding a New Tool

1. Create `backend/app/tools/your_tool.py`
2. Inherit from `BaseTool`
3. Implement `execute()` method
4. Add to orchestrator in `chat.py`

### Adding a New Agent

1. Create `backend/app/agents/your_agent.py`
2. Inherit from `BaseAgent`
3. Implement `execute()` method
4. Add to orchestrator workflow

### Modifying Prompts

Edit `backend/app/core/prompt_templates.py`

### Changing UI

Edit components in `frontend/src/components/`

## Environment Variables

### Backend (.env)

```env
# Required
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...

# Optional
DEFAULT_LLM_PROVIDER=openai
DEFAULT_MODEL=gpt-4-turbo-preview
CHROMA_PERSIST_DIRECTORY=./data/chroma
LANGCHAIN_TRACING_V2=false
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Common Code Patterns

### Creating an LLM Instance

```python
from app.dependencies import get_llm_factory

llm_factory = get_llm_factory()
llm = llm_factory.create_llm(
    provider="openai",
    model="gpt-4",
    temperature=0.7
)
```

### Using Memory Service

```python
from app.dependencies import get_memory_service

memory = get_memory_service()
memory.add_message(session_id, MessageRole.USER, "Hello")
history = memory.get_chat_history(session_id)
```

### Using RAG Service

```python
from app.dependencies import get_rag_service

rag = get_rag_service()
result = await rag.process_document(filename, content, file_type, size)
results = await rag.search_documents(query, top_k=5)
```

### Creating a Tool

```python
from app.tools.base import BaseTool, ToolOutput

class MyTool(BaseTool):
    name = "my_tool"
    description = "What this tool does"
    
    async def execute(self, input: str) -> ToolOutput:
        try:
            result = do_something(input)
            return ToolOutput(success=True, result=result)
        except Exception as e:
            return ToolOutput(success=False, error=str(e))
```

### API Request Example

```python
# Python
import requests

response = requests.post(
    "http://localhost:8000/api/chat",
    json={
        "message": "Hello",
        "llm_provider": "openai",
        "use_tools": True
    }
)
print(response.json())
```

```javascript
// JavaScript
const response = await fetch('http://localhost:8000/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: 'Hello',
    llm_provider: 'openai',
    use_tools: true
  })
});
const data = await response.json();
```

## Debugging Tips

### Backend Debugging

```python
# Add logging
from app.utils.logger import get_logger
logger = get_logger(__name__)
logger.info("Debug message", extra_data="value")

# Enable verbose mode
orchestrator = MultiAgentOrchestrator(llm, tools, verbose=True)

# Check health
curl http://localhost:8000/api/health/detailed
```

### Frontend Debugging

```javascript
// Console logging
console.log('Debug:', data);

// React DevTools
// Install React DevTools browser extension

// Network tab
// Check browser DevTools Network tab for API calls
```

### Docker Debugging

```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Execute commands in container
docker-compose exec backend bash
docker-compose exec frontend sh

# Check container status
docker-compose ps
```

## Testing

### Backend Tests

```python
# test_agents.py
import pytest
from app.agents.research_agent import ResearchAgent

@pytest.mark.asyncio
async def test_research_agent():
    agent = ResearchAgent(llm, tools)
    result = await agent.execute({"query": "test"})
    assert result["success"] == True
```

### Frontend Tests

```javascript
// Component.test.tsx
import { render, screen } from '@testing-library/react';
import ChatInterface from './ChatInterface';

test('renders chat interface', () => {
  render(<ChatInterface />);
  expect(screen.getByText(/chat/i)).toBeInTheDocument();
});
```

## Performance Optimization

### Backend

```python
# Use async/await
async def process_data():
    result = await async_operation()
    return result

# Cache embeddings
@lru_cache(maxsize=1000)
def get_embedding(text: str):
    return embedding_service.embed_text(text)

# Batch operations
embeddings = await embedding_service.embed_texts(texts)
```

### Frontend

```javascript
// Use React Query caching
const { data } = useQuery({
  queryKey: ['chat', sessionId],
  queryFn: () => chatAPI.getHistory(sessionId),
  staleTime: 5 * 60 * 1000, // 5 minutes
});

// Lazy load components
const AgentDebugPanel = lazy(() => import('./AgentDebugPanel'));
```

## Troubleshooting Quick Fixes

### "Module not found"
```bash
# Backend
pip install -r requirements.txt

# Frontend
rm -rf node_modules && npm install
```

### "Port already in use"
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
PORT=8001 python -m app.main
```

### "API key not configured"
```bash
# Check .env file exists
ls -la backend/.env

# Verify key is set
cat backend/.env | grep API_KEY
```

### "ChromaDB error"
```bash
# Reset database
rm -rf backend/data/chroma
mkdir -p backend/data/chroma
```

### "CORS error"
```python
# Update backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Useful Links

- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000
- **LangChain**: https://python.langchain.com/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Next.js**: https://nextjs.org/docs

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-agent

# Make changes and commit
git add .
git commit -m "Add new agent"

# Push to remote
git push origin feature/new-agent

# Create pull request on GitHub
```

## Production Checklist

- [ ] Environment variables configured
- [ ] API keys in secrets manager
- [ ] CORS origins set correctly
- [ ] Debug mode disabled
- [ ] Logging configured
- [ ] Health checks working
- [ ] SSL certificate installed
- [ ] Backups configured
- [ ] Monitoring enabled
- [ ] Load testing completed

---

**Pro Tip**: Bookmark this page for quick reference during development!
