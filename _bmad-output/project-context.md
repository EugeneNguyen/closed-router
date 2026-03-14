---
project_name: 'closed-router'
user_name: 'Eugene'
date: '2026-03-14'
sections_completed:
  - technology_stack
  - language_rules
  - framework_rules
  - testing_rules
  - code_quality
  - workflow_rules
  - critical_rules
status: 'complete'
rule_count: 35
optimized_for_llm: true
---

# Project Context for AI Agents

_This file contains critical rules and patterns that AI agents must follow when implementing code in this project. Focus on unobvious details that agents might otherwise miss._

---

## Technology Stack & Versions

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| Language | Python | ≥3.9 | Primary runtime |
| Web Framework | FastAPI | ≥0.110 | Async HTTP framework |
| HTTP Client | httpx | ≥0.27 | Upstream provider requests |
| ASGI Server | Uvicorn | ≥0.24 | Production server |
| Config | tomli | ≥2.0 | TOML configuration parsing |

**Version Constraints:**
- Python 3.9+ required for modern type hints (`str | None` syntax)
- httpx required for async streaming (not requests library)

---

## Critical Implementation Rules

### Language-Specific Rules (Python)

**Type Hints:**
- Use Python 3.9+ union syntax: `str | None` (NOT `Optional[str]`)
- Use lowercase generic syntax: `list[str]`, `dict[str, int]` (NOT `List[str]`)
- Module-level type hints for public functions required
- Use `AsyncIterator` from `typing` for async generators

**Async Patterns:**
- Always use `async with` for httpx.AsyncClient
- Streaming responses MUST use async generators with proper cleanup in `finally`
- Catch `(httpx.ReadError, httpcore.ReadError)` for stream failures

**Error Handling:**
- Provider fallback on HTTP 5xx or 429 (rate limit)
- Silent failure acceptable in streaming (return early, log if needed)
- Always close upstream connections in `finally` block

**Configuration:**
- Module-level config caching pattern (load once at import)
- Use `Path.open("rb")` with tomli for TOML parsing
- Provide sensible defaults in config loader functions

### Framework-Specific Rules (FastAPI)

**Route Handlers:**
- Use `Request` and `Response` objects directly (not Pydantic models for proxy)
- Streaming: Return `StreamingResponse` with async generator
- All routes should be `async def` (no sync handlers)

**Request Handling:**
- Use `await request.body()` for raw body access
- Use `request.headers.get()` for header access (case-insensitive)
- Use `request.query_params` for query string passthrough

**Response Building:**
- Build upstream headers with `User-Agent: llm-router/0.1.0`
- Filter hop-by-hop headers before returning (`connection`, `transfer-encoding`, etc.)
- Use `Response(content=..., status_code=..., media_type=...)` for non-streaming

**Application Structure:**
- Single FastAPI app instance at module level
- Router state initialized at import time (not per-request)
- Use `@app.api_route()` for catch-all fallback routes

### Testing Rules

**Test Organization:**
- Place tests in `tests/` directory at project root
- Mirror source structure: `tests/test_app.py`, `tests/test_router.py`
- Use pytest as test framework

**Test Patterns:**
- Use `pytest-asyncio` for async test functions
- Mock httpx.AsyncClient with `pytest-httpx` or `respx`
- Test provider selection, fallback logic, and streaming separately

**Coverage Requirements:**
- Target 80% coverage minimum
- Cover error paths: 5xx responses, 429 rate limits, connection errors
- Test streaming response cleanup (ensure connections closed)

### Code Quality & Style Rules

**Naming Conventions:**
- Files: `snake_case.py`
- Functions: `snake_case()`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Private functions: `_leading_underscore()`

**Code Organization:**
- One module per concern (app, settings, router, main)
- Dataclasses for data models (no Pydantic unless validation needed)
- Module-level constants for configuration values

**Import Order:**
1. Standard library
2. Third-party packages
3. Local imports

**Documentation:**
- Docstrings optional for simple functions
- Type hints required for all public functions
- Comments for non-obvious logic (e.g., weighted round-robin algorithm)

### Development Workflow Rules

**Running the Server:**
```bash
# Development
llm-router --reload

# Production
llm-router --host 0.0.0.0 --port 2509
```

**Configuration:**
- Edit `llm_router.toml` for provider configuration
- Mount config file read-only in Docker: `./llm_router.toml:/app/llm_router.toml:ro`
- Never commit API keys to repository

**Docker Workflow:**
```bash
docker compose up --build
```

**Git Conventions:**
- Feature branches from main
- Descriptive commit messages

### Critical Don't-Miss Rules

**Anti-Patterns to Avoid:**
- ❌ NEVER use `Optional[str]` - use `str | None`
- ❌ NEVER use `requests` library - use `httpx` for async
- ❌ NEVER forget to close httpx clients - always use `async with`
- ❌ NEVER leak upstream response connections - use `finally` blocks
- ❌ NEVER modify shared state in request handlers (router_state is read-only)

**Edge Cases:**
- Handle empty `models` list in provider (return `None` from `next_model()`)
- Handle missing `model` in request (auto-select from provider)
- Handle provider returning no models (skip in selection)
- Handle all providers failing (return 502)

**Security Rules:**
- API keys in config file, not environment variables (current pattern)
- Pass through Authorization header if no provider API key set
- Mount config read-only in Docker

**Performance Gotchas:**
- Don't buffer entire streaming response - yield chunks immediately
- Don't create new AsyncClient per request - use context manager
- Don't copy payload if None - check before `.copy()`

---

## Usage Guidelines

**For AI Agents:**
- Read this file before implementing any code
- Follow ALL rules exactly as documented
- When in doubt, prefer the more restrictive option
- Update this file if new patterns emerge

**For Humans:**
- Keep this file lean and focused on agent needs
- Update when technology stack changes
- Review quarterly for outdated rules
- Remove rules that become obvious over time

---

_Last Updated: 2026-03-14_
