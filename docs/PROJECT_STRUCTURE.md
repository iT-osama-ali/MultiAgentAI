# MultiAgentAI - Project Structure

```
MultiAgentAI/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                      # FastAPI application entry
│   │   ├── config.py                    # Configuration management
│   │   ├── dependencies.py              # Dependency injection
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── chat.py              # Chat endpoints
│   │   │   │   ├── upload.py            # File upload endpoints
│   │   │   │   ├── agents.py            # Agent management
│   │   │   │   ├── models.py            # Model switching
│   │   │   │   └── health.py            # Health checks
│   │   │   └── middleware/
│   │   │       ├── __init__.py
│   │   │       ├── error_handler.py     # Global error handling
│   │   │       ├── rate_limiter.py      # Rate limiting
│   │   │       └── logging.py           # Request logging
│   │   │
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                  # Base agent class
│   │   │   ├── research_agent.py        # Research agent
│   │   │   ├── tool_agent.py            # Tool execution agent
│   │   │   ├── summarizer_agent.py      # Summarization agent
│   │   │   ├── memory_agent.py          # Memory management agent
│   │   │   └── orchestrator.py          # LangGraph orchestrator
│   │   │
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                  # Base tool interface
│   │   │   ├── web_search.py            # Web search tool
│   │   │   ├── calculator.py            # Calculator tool
│   │   │   ├── document_retriever.py    # RAG retriever tool
│   │   │   └── custom_functions.py      # Custom tool examples
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── llm_service.py           # LLM provider abstraction
│   │   │   ├── rag_service.py           # RAG pipeline
│   │   │   ├── memory_service.py        # Memory management
│   │   │   ├── vector_service.py        # Vector DB operations
│   │   │   └── embedding_service.py     # Embedding generation
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py                  # Chat models
│   │   │   ├── agent.py                 # Agent models
│   │   │   ├── document.py              # Document models
│   │   │   └── memory.py                # Memory models
│   │   │
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── llm_factory.py           # LLM factory pattern
│   │   │   ├── prompt_templates.py      # Prompt management
│   │   │   └── exceptions.py            # Custom exceptions
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── logger.py                # Logging utilities
│   │       ├── text_processing.py       # Text chunking, etc.
│   │       └── validators.py            # Input validation
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_agents.py
│   │   ├── test_tools.py
│   │   ├── test_rag.py
│   │   └── test_api.py
│   │
│   ├── data/
│   │   ├── chroma/                      # ChromaDB storage
│   │   └── uploads/                     # Uploaded files
│   │
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx
│   │   │   └── globals.css
│   │   │
│   │   ├── components/
│   │   │   ├── chat/
│   │   │   │   ├── ChatInterface.tsx
│   │   │   │   ├── MessageList.tsx
│   │   │   │   ├── MessageInput.tsx
│   │   │   │   └── ThinkingIndicator.tsx
│   │   │   │
│   │   │   ├── upload/
│   │   │   │   ├── FileUpload.tsx
│   │   │   │   └── DocumentList.tsx
│   │   │   │
│   │   │   ├── agent/
│   │   │   │   ├── AgentDebugPanel.tsx
│   │   │   │   ├── AgentStepViewer.tsx
│   │   │   │   └── ToolExecutionLog.tsx
│   │   │   │
│   │   │   └── ui/
│   │   │       ├── ModelSwitcher.tsx
│   │   │       ├── Sidebar.tsx
│   │   │       └── Header.tsx
│   │   │
│   │   ├── lib/
│   │   │   ├── api.ts                   # API client
│   │   │   ├── types.ts                 # TypeScript types
│   │   │   └── utils.ts                 # Utilities
│   │   │
│   │   └── hooks/
│   │       ├── useChat.ts
│   │       ├── useAgents.ts
│   │       └── useFileUpload.ts
│   │
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── next.config.js
│   └── Dockerfile
│
├── docker-compose.yml
├── .gitignore
├── README.md
└── ARCHITECTURE.md
```

## Key Architectural Decisions

1. **Separation of Concerns**: Clear boundaries between API, agents, services, and infrastructure
2. **Dependency Injection**: Services injected via FastAPI dependencies for testability
3. **Factory Pattern**: LLM factory allows runtime switching between providers
4. **LangGraph Orchestration**: State machine for complex multi-agent workflows
5. **Async-First**: All I/O operations are async for better performance
6. **Type Safety**: Pydantic models for validation, TypeScript for frontend
7. **Scalability**: Stateless API design, vector DB for horizontal scaling
8. **Observability**: Structured logging, health checks, debug endpoints
