# Source Tree Analysis

> **Generated:** 2026-03-14

---

## Project Structure

```
closed-router/
├── llm_router/              # Main application package
│   ├── __init__.py           # Package initialization
│   ├── app.py                # FastAPI application & route handlers ★
│   ├── settings.py           # Configuration models (Pydantic)
│   ├── router.py             # Routing logic (weighted selection, fallback)
│   └── main.py               # CLI entry point (uvicorn runner)
│
├── docs/                     # Generated documentation (this folder)
│   ├── index.md              # Master documentation index
│   ├── project-overview.md   # Project summary
│   ├── architecture.md       # Technical architecture
│   ├── api-contracts.md      # API endpoint documentation
│   ├── development-guide.md  # Development setup
│   ├── deployment-guide.md   # Docker deployment
│   └── source-tree-analysis.md # This file
│
├── _bmad/                    # BMAD framework files
├── _bmad-output/             # BMAD output files
├── design-artifacts/         # Design documentation
│
├── pyproject.toml            # Python package configuration ★
├── llm_router.toml           # Application configuration ★
├── Dockerfile                # Container build definition
├── docker-compose.yml        # Docker orchestration
├── README.md                 # Project readme
└── .gitignore                # Git ignore patterns
```

---

## Critical Folders

| Folder | Purpose | Entry Point |
|--------|---------|-------------|
| `llm_router/` | Core application logic | `app.py`, `main.py` |
| `.` (root) | Configuration & deployment | `pyproject.toml`, `llm_router.toml` |

---

## Key Files

### Application Entry Points

| File | Type | Description |
|------|------|-------------|
| `llm_router/main.py` | Entry | CLI command `llm-router` |
| `llm_router/app.py` | Core | FastAPI routes and handlers |

### Configuration Files

| File | Format | Purpose |
|------|--------|---------|
| `pyproject.toml` | TOML | Python package metadata, dependencies |
| `llm_router.toml` | TOML | Application config (providers, weights) |
| `Dockerfile` | Dockerfile | Container build instructions |
| `docker-compose.yml` | YAML | Docker Compose configuration |

### Source Files

| File | Lines | Description |
|------|-------|-------------|
| `llm_router/__init__.py` | 3 | Package init |
| `llm_router/app.py` | ~100 | FastAPI app, routes, streaming |
| `llm_router/settings.py` | ~50 | Pydantic config models |
| `llm_router/router.py` | ~50 | Provider selection, fallback |
| `llm_router/main.py` | ~20 | CLI entry point |

---

## Import Relationships

```
main.py
    └── app.py (imports settings, router)
         ├── settings.py (config models)
         └── router.py (provider logic)
```

---

## Module Responsibilities

### llm_router/app.py
- FastAPI application initialization
- Route handlers for OpenAI-compatible endpoints
- Streaming response implementation
- Request proxying to upstream providers

### llm_router/settings.py
- Pydantic models for configuration validation
- TOML configuration loading
- Provider model definitions

### llm_router/router.py
- Weighted round-robin provider selection
- Fallback logic on provider failure
- Model selection from provider pool

### llm_router/main.py
- CLI entry point
- Uvicorn server configuration
- Command-line argument parsing
