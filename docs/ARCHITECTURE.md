# System Architecture Documentation

## Overview

MultiAgentAI is built using a layered architecture pattern with clear separation of concerns. This document explains the architectural decisions and design patterns used.

## Architecture Layers

### 1. Presentation Layer (Frontend)

**Technology**: Next.js 14, React, TypeScript, Tailwind CSS

**Components**:
- `ChatInterface`: Main chat UI with message history
- `MessageList`: Displays conversation with markdown support
- `MessageInput`: User input with keyboard shortcuts
- `Sidebar`: Configuration and file upload
- `ModelSwitcher`: LLM provider selection
- `AgentDebugPanel`: Shows agent reasoning steps
- `FileUpload`: Document upload with drag-and-drop

**Design Patterns**:
- **Component Composition**: Small, reusable components
- **React Query**: Server state management and caching
- **Custom Hooks**: Encapsulated logic (useChat, useAgents)
- **TypeScript**: Type safety across the application

### 2. API Gateway Layer

**Technology**: FastAPI, Pydantic

**Responsibilities**:
- Request validation using Pydantic models
- CORS handling for cross-origin requests
- Error handling and standardized responses
- Route organization by feature

**Endpoints**:
```
/api/chat          - Conversational AI
/api/upload        - Document management
/api/agents        - Agent information
/api/models        - LLM provider management
/api/health        - System health checks
```

**Design Patterns**:
- **Dependency Injection**: Services injected via FastAPI dependencies
- **Request/Response Models**: Pydantic for validation
- **Middleware**: CORS, error handling, logging

### 3. Orchestration Layer

**Technology**: LangGraph, LangChain

**Core Component**: `MultiAgentOrchestrator`

**Agent State Machine**:
```
┌─────────┐
│ Router  │ - Analyzes query and determines routing
└────┬────┘
     │
     ├─→ Tool Agent ─→ Research Agent ─→ Summarizer ─→ Finalize
     ├─→ Research Agent ─→ Summarizer ─→ Finalize
     └─→ Direct Response ─→ Finalize
```

**Agents**:

1. **Research Agent**
   - Purpose: Information gathering and analysis
   - Tools: Can use all available tools
   - Output: Comprehensive research results

2. **Tool Agent**
   - Purpose: Execute specific tools
   - Tools: Calculator, Web Search, Document Retriever
   - Output: Tool execution results

3. **Summarizer Agent**
   - Purpose: Condense information
   - Tools: None (direct LLM)
   - Output: Concise summary

4. **Memory Agent** (Implicit)
   - Purpose: Context management
   - Handled by MemoryService

**Design Patterns**:
- **State Machine**: LangGraph for workflow orchestration
- **Strategy Pattern**: Different agents for different tasks
- **Chain of Responsibility**: Agents pass results to next agent

### 4. Service Layer

**Purpose**: Business logic and external integrations

**Services**:

1. **LLMService** (via LLMFactory)
   - Creates LLM instances based on provider
   - Handles API key management
   - Supports OpenAI, Anthropic, Gemini
   - Pattern: **Factory Pattern**

2. **RAGService**
   - Document processing pipeline
   - Chunking and embedding generation
   - Semantic search coordination
   - Pattern: **Facade Pattern**

3. **MemoryService**
   - Conversation history management
   - Short-term memory (recent messages)
   - Long-term memory (vector storage)
   - Pattern: **Repository Pattern**

4. **VectorService**
   - ChromaDB operations
   - Embedding storage and retrieval
   - Similarity search
   - Pattern: **Data Access Object**

5. **EmbeddingService**
   - Text to vector conversion
   - Batch embedding generation
   - Pattern: **Service Pattern**

### 5. Tool Layer

**Purpose**: Executable functions for agents

**Tools**:

1. **CalculatorTool**
   - Safe mathematical expression evaluation
   - AST-based parsing (no eval())
   - Error handling

2. **WebSearchTool**
   - Mock implementation (easily replaceable)
   - Structured search results
   - Can integrate with SerpAPI, Google Custom Search

3. **DocumentRetrieverTool**
   - Semantic search over uploaded documents
   - Integrates with RAGService
   - Returns relevant chunks with scores

**Design Pattern**: **Command Pattern** - Each tool is a self-contained command

### 6. Data Layer

**Technologies**:
- **ChromaDB**: Vector database for embeddings
- **In-Memory**: Conversation history (can be replaced with Redis/PostgreSQL)
- **File System**: Document uploads

**Data Models** (Pydantic):
- `ChatMessage`: Single message in conversation
- `ChatRequest/Response`: API contracts
- `Document`: Uploaded document metadata
- `DocumentChunk`: Text chunk with embedding
- `AgentState`: Agent execution state

## Key Design Patterns

### 1. Factory Pattern (LLMFactory)

```python
llm = llm_factory.create_llm(
    provider="openai",
    model="gpt-4",
    temperature=0.7
)
```

**Benefits**:
- Easy to add new LLM providers
- Centralized configuration
- Runtime provider switching

### 2. Dependency Injection

```python
@router.post("/chat")
async def chat(
    request: ChatRequest,
    llm_factory: LLMFactory = Depends(get_llm_factory),
    memory_service: MemoryService = Depends(get_memory_service),
):
    ...
```

**Benefits**:
- Testability (easy to mock dependencies)
- Loose coupling
- Clear dependencies

### 3. Repository Pattern (MemoryService)

```python
memory_service.add_message(session_id, role, content)
history = memory_service.get_chat_history(session_id)
```

**Benefits**:
- Abstraction over data storage
- Easy to swap implementations
- Consistent interface

### 4. State Machine (LangGraph)

```python
workflow = StateGraph(AgentState)
workflow.add_node("router", self._route_query)
workflow.add_node("research", self._run_research)
workflow.add_conditional_edges("router", self._should_use_tools, {...})
```

**Benefits**:
- Clear workflow visualization
- Easy to modify agent coordination
- Built-in state management

## Data Flow

### Chat Request Flow

```
1. User sends message via frontend
   ↓
2. API receives ChatRequest
   ↓
3. Validate request (Pydantic)
   ↓
4. Add message to memory
   ↓
5. Create LLM instance (Factory)
   ↓
6. Initialize tools
   ↓
7. Create orchestrator with agents
   ↓
8. Execute LangGraph workflow
   ├─→ Router analyzes query
   ├─→ Tool Agent executes tools (if needed)
   ├─→ Research Agent gathers info
   ├─→ Summarizer condenses (if needed)
   └─→ Finalize response
   ↓
9. Add response to memory
   ↓
10. Return ChatResponse
   ↓
11. Frontend displays message
```

### RAG Pipeline Flow

```
1. User uploads document
   ↓
2. Extract text (PDF/DOCX/TXT)
   ↓
3. Clean and preprocess text
   ↓
4. Chunk text (RecursiveCharacterTextSplitter)
   ↓
5. Generate embeddings (OpenAI)
   ↓
6. Store in ChromaDB
   ↓
7. Return document ID

Query Flow:
1. User asks question
   ↓
2. Generate query embedding
   ↓
3. Semantic search in ChromaDB
   ↓
4. Retrieve top-k chunks
   ↓
5. Format as context
   ↓
6. LLM generates answer with context
```

## Scalability Considerations

### Current Architecture

- **Stateless API**: Can run multiple instances
- **Local Vector DB**: ChromaDB with persistence
- **In-Memory Sessions**: Stored in application memory

### Production Scaling

1. **Horizontal Scaling**
   - Deploy multiple API instances behind load balancer
   - Use Redis for session storage
   - Use managed vector DB (Pinecone, Weaviate)

2. **Caching**
   - Redis for LLM responses
   - CDN for frontend assets
   - Embedding cache

3. **Async Processing**
   - Celery for background tasks
   - Message queue for document processing
   - Streaming responses with SSE

4. **Database**
   - PostgreSQL for persistent data
   - Separate read replicas
   - Connection pooling

## Security Considerations

1. **API Keys**: Stored in environment variables, never exposed to frontend
2. **Input Validation**: Pydantic models validate all inputs
3. **File Upload**: Size limits, type validation, virus scanning (recommended)
4. **Rate Limiting**: Can be added via middleware
5. **CORS**: Configured for specific origins
6. **SQL Injection**: Not applicable (no SQL database)
7. **XSS**: React escapes by default

## Monitoring & Observability

### Logging

- **Structured Logging**: Using structlog
- **Log Levels**: DEBUG, INFO, WARNING, ERROR
- **Context**: Request ID, session ID, user ID

### Metrics (Recommended)

- Request latency
- LLM token usage
- Agent execution time
- Error rates
- Vector search performance

### Tracing (Optional)

- LangSmith integration for LLM tracing
- OpenTelemetry for distributed tracing

## Testing Strategy

### Unit Tests

- Service layer logic
- Tool implementations
- Utility functions

### Integration Tests

- API endpoints
- Agent workflows
- RAG pipeline

### E2E Tests

- Full user workflows
- Multi-agent scenarios

## Deployment Architecture

### Development

```
┌─────────────┐     ┌─────────────┐
│  Frontend   │────▶│   Backend   │
│ localhost:  │     │ localhost:  │
│    3000     │     │    8000     │
└─────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │   ChromaDB  │
                    │   (local)   │
                    └─────────────┘
```

### Production (Docker)

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Nginx/    │────▶│   Backend   │────▶│  ChromaDB   │
│   Traefik   │     │  Container  │     │  Container  │
└──────┬──────┘     └─────────────┘     └─────────────┘
       │
       │            ┌─────────────┐
       └───────────▶│  Frontend   │
                    │  Container  │
                    └─────────────┘
```

### Cloud (AWS Example)

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   CloudFront│────▶│     ALB     │────▶│     ECS     │
│    (CDN)    │     │             │     │  (Backend)  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                    ┌─────────────┐     ┌──────▼──────┐
                    │     S3      │     │   RDS/      │
                    │  (Frontend) │     │  DynamoDB   │
                    └─────────────┘     └─────────────┘
```

## Technology Choices Rationale

### Backend: FastAPI

- **Async support**: Better performance for I/O operations
- **Type hints**: Better IDE support and validation
- **Auto documentation**: Swagger UI out of the box
- **Modern**: Python 3.11+ features

### Frontend: Next.js

- **SSR/SSG**: Better SEO and performance
- **File-based routing**: Intuitive structure
- **API routes**: Can add backend logic if needed
- **TypeScript**: Type safety

### Vector DB: ChromaDB

- **Embedded**: No separate server needed
- **Simple API**: Easy to use
- **Persistence**: Data survives restarts
- **Upgradeable**: Can switch to Pinecone/Weaviate later

### Orchestration: LangGraph

- **Visual workflows**: Easy to understand
- **State management**: Built-in
- **Flexibility**: Can create complex agent interactions
- **LangChain integration**: Works with existing tools

## Conclusion

This architecture provides:
- **Modularity**: Easy to modify individual components
- **Scalability**: Can grow from prototype to production
- **Maintainability**: Clear structure and patterns
- **Testability**: Dependency injection and separation of concerns
- **Extensibility**: Easy to add new agents, tools, or LLM providers

The system is designed to be both a learning resource and a production-ready foundation for AI agent applications.
