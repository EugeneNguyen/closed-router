# closed-router
An Python package which can route LLM service and combine into a single local endpoint.

## Usage
Install dependencies (editable or normal install):

```bash
pip install -e .
```

Edit the default config file and run the server:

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

[[providers]]
name = "openai-backup"
type = "openai"
base_url = "https://api.openai.com"
api_key = "sk-..."
weight = 1
models = ["gpt-4o-mini"]
```

```bash
llm-router --host 0.0.0.0 --port 2509
```

### Endpoints
- `GET /models`
- `POST /chat/completions`
- `POST /completions`
- `POST /embeddings`
- `ANY /{path}` fallback to upstream

Routing behavior:
- Weighted round-robin across providers.
- If a provider returns 5xx or 429, the router falls back to the next provider.
- If `model` is omitted, it is selected round-robin from the provider's `models` list.

### Configuration
- `llm_router.toml` in repo root
- `[[providers]]` entries define upstreams with weighted round-robin and fallback
- `models` are round-robin selected only when the request omits `model`

## Docker
Build and run:

```bash
docker build -t llm-router .
docker run --rm -p 2509:2509 -v ./llm_router.toml:/app/llm_router.toml:ro llm-router
```

## Docker Compose

```bash
docker compose up --build
```
