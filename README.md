# closed-router
An Python package which can route LLM service and combine into a single local endpoint.

## Usage
Install dependencies (editable or normal install):

```bash
pip install -e .
```

Edit the default config file and run the server:

```toml
[openai]
base_url = "https://api.openai.com"
api_key = "sk-..."

[router]
upstream_timeout = 120
```

```bash
llm-router --host 0.0.0.0 --port 2509
```

### Endpoints
- `GET /v1/models`
- `POST /v1/chat/completions`
- `POST /v1/completions`
- `POST /v1/embeddings`
- `ANY /v1/{path}` fallback to upstream

### Configuration
- `llm_router.toml` in repo root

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
