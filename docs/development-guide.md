# Development Guide

> **Generated:** 2026-03-14

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | ≥3.9 | Primary runtime |
| pip | Latest | Package manager |
| Docker | Latest | Optional, for containerized dev |

---

## Installation

### Standard Install

```bash
# Clone the repository
git clone <repository-url>
cd closed-router

# Install in editable mode
pip install -e .
```

### Development Install

```bash
pip install -e .
```

---

## Configuration

### Application Configuration

Edit `llm_router.toml` in the project root:

```toml
[router]
upstream_timeout = 120

[[providers]]
name = "openai-primary"
type = "openai"
base_url = "https://api.openai.com"
api_key = "sk-your-api-key-here"
weight = 2
models = ["gpt-4o-mini", "gpt-4o"]

[[providers]]
name = "openai-backup"
type = "openai"
base_url = "https://api.openai.com"
api_key = "sk-your-backup-key-here"
weight = 1
models = ["gpt-4o-mini"]
```

### Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `upstream_timeout` | int | Request timeout in seconds |
| `name` | string | Provider identifier |
| `type` | string | Provider type (`openai`) |
| `base_url` | string | Upstream API URL |
| `api_key` | string | API key for authentication |
| `weight` | int | Load balancing weight |
| `models` | array | Available models |

---

## Running the Server

### Direct Execution

```bash
# Default settings
llm-router

# Custom host and port
llm-router --host 0.0.0.0 --port 2509

# With auto-reload (development)
llm-router --host 0.0.0.0 --port 2509 --reload
```

### Programmatic Execution

```bash
# Using uvicorn directly
uvicorn llm_router.app:app --host 0.0.0.0 --port 2509

# With reload
uvicorn llm_router.app:app --host 0.0.0.0 --port 2509 --reload
```

---

## Project Structure

```
llm_router/
├── __init__.py     # Package init
├── app.py          # FastAPI application
├── settings.py     # Configuration models
├── router.py       # Routing logic
└── main.py         # CLI entry point
```

---

## Development Workflow

### 1. Make Changes

Edit source files in `llm_router/`

### 2. Test Locally

```bash
# Start server with reload
llm-router --reload

# Test endpoint
curl http://localhost:2509/models
```

### 3. Verify with Client

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:2509/v1",
    api_key="any-key"  # Router handles upstream auth
)

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```

---

## Testing

### Manual Testing

```bash
# List models
curl http://localhost:2509/models

# Chat completion
curl -X POST http://localhost:2509/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"Hello"}]}'
```

### Automated Tests

No automated tests are currently configured in this project.

---

## Common Tasks

### Add a New Provider

1. Edit `llm_router.toml`
2. Add new `[[providers]]` section
3. Restart server

### Change Load Balancing

Adjust `weight` values in configuration:
- Higher weight = more traffic
- Weight 2:1 ratio means 67%:33% split

### Add New Endpoint

1. Edit `llm_router/app.py`
2. Add new route handler
3. Implement proxy logic if needed

---

## Debugging

### Enable Debug Logging

```bash
# Set log level
export LOG_LEVEL=DEBUG
llm-router
```

### Check Configuration

```python
from llm_router.settings import Settings
settings = Settings()
print(settings.providers)
```

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | ≥0.110 | Web framework |
| httpx | ≥0.27 | Async HTTP client |
| uvicorn | ≥0.24 | ASGI server |
| tomli | ≥2.0 | TOML parsing |

---

## Troubleshooting

### Import Errors

```bash
# Ensure dependencies installed
pip install -e .

# Or manually
pip install fastapi httpx uvicorn tomli
```

### Port Already in Use

```bash
# Use different port
llm-router --port 2510
```

### Provider Not Responding

- Check `base_url` is correct
- Verify `api_key` is valid
- Check `upstream_timeout` is sufficient
