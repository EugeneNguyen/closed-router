# Architecture

> **Generated:** 2026-03-14

---

## Executive Summary

closed-router implements an **API Gateway Pattern** that provides a unified OpenAI-compatible interface for multiple upstream LLM providers. The architecture prioritizes simplicity, reliability, and drop-in compatibility with existing OpenAI SDKs.

---

## Technology Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| Runtime | Python | ≥3.9 | Primary language |
| Framework | FastAPI | ≥0.110 | Async HTTP framework |
| HTTP Client | httpx | ≥0.27 | Async upstream requests |
| Server | Uvicorn | ≥0.24 | ASGI server |
| Config | tomli | ≥2.0 | TOML parsing |
| Container | Docker | - | Deployment |

---

## Architecture Pattern

### API Gateway / Reverse Proxy

```
┌─────────────┐     ┌─────────────────┐     ┌──────────────────┐
│   Client    │────▶│  closed-router   │────▶│  Provider 1      │
│  (OpenAI    │     │   (FastAPI)       │     │  (OpenAI API)     │
│   SDK)      │     │                  │     ├──────────────────┘
└─────────────┘     │  Weighted       │     ┌──────────────────┐
                      │  Round-Robin    │────▶│  Provider 2      │
                      │  Selection      │     │  (Anthropic)      │
                      │  + Fallback     │     └──────────────────┘
                      └─────────────────┘
```

### Key Components

| Component | File | Responsibility |
|-----------|------|----------------|
| App | `llm_router/app.py` | FastAPI app, route handlers, streaming |
| Settings | `llm_router/settings.py` | Pydantic configuration models |
| Router | `llm_router/router.py` | Provider selection, fallback logic |
| Config | `llm_router.toml` | Provider definitions, weights, models |

---

## Request Flow

1. **Request In** → FastAPI receives OpenAI-compatible request
2. **Provider Selection** → Router selects provider via weighted round-robin
3. **Proxy Request** → httpx forwards to upstream provider
4. **Response Handling** → Stream or return response to client
5. **Error Handling** → On 5xx/429, fallback to next provider

---

## Data Architecture

### Configuration-Driven

No database required. All configuration via TOML:

```toml
[router]
upstream_timeout = 120

[[providers]]
name = "openai-primary"
type = "openai"
base_url = "https://api.openai.com"
api_key = "sk-..."
weight = 2
models = ["gpt-4o-mini", "gpt-4o"]
```

### Provider Model

```python
@dataclass
class Provider:
    name: str
    provider_type: str
    base_url: str
    api_key: str | None
    weight: int
    models: list[str]
```

---

## Component Overview

### llm_router/app.py

Main FastAPI application with:
- Route handlers for OpenAI-compatible endpoints
- Streaming response support via `StreamingResponse`
- Request proxying to upstream providers

### llm_router/router.py

Core routing logic:
- `select_provider()` - Weighted round-robin selection
- Fallback mechanism on HTTP errors

### llm_router/settings.py

Pydantic models for configuration:
- `RouterConfig` - Global router settings
- `Provider` - Individual provider configuration
- `Settings` - Combined application settings

---

## Deployment Architecture

### Docker Container

```
┌────────────────────────────────────┐
│         Docker Container           │
│  ┌──────────────────────────────┐  │
│  │    Uvicorn ASGI Server       │  │
│  │    (Port 2509)               │  │
│  └──────────────────────────────┘  │
│  ┌──────────────────────────────┐  │
│  │    FastAPI Application       │  │
│  │    (llm_router)              │  │
│  └──────────────────────────────┘  │
│  ┌──────────────────────────────┐  │
│  │    Config Volume Mount       │  │
│  │    (/app/llm_router.toml)    │  │
│  └──────────────────────────────┘  │
└────────────────────────────────────┘
```

### Docker Compose

Single-service deployment with volume mount for configuration.

---

## Security Considerations

- API keys stored in configuration file (not environment variables currently)
- No authentication on the router itself (relies on upstream provider auth)
- Config file should be secured via file permissions

---

## Scalability

- **Horizontal**: Deploy multiple instances behind load balancer
- **Vertical**: Increase upstream_timeout for longer-running requests
- **Stateless**: No shared state between instances
