# API Contracts

> **Generated:** 2026-03-14

---

## Overview

closed-router provides an **OpenAI-compatible API** that proxies requests to configured upstream providers. All endpoints follow OpenAI's API specification for drop-in compatibility.

---

## Base URL

```
http://localhost:2509
```

---

## Endpoints

### List Models

```
GET /models
```

Returns a list of available models from all configured providers.

**Response:**
```json
{
  "object": "list",
  "data": [
    {
      "id": "gpt-4o-mini",
      "object": "model",
      "created": 1686935002,
      "owned_by": "openai"
    }
  ]
}
```

---

### Chat Completions

```
POST /chat/completions
```

Creates a chat completion request. Proxies to upstream providers with load balancing.

**Request Headers:**
```
Authorization: Bearer <your-api-key>
Content-Type: application/json
```

**Request Body:**
```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ],
  "stream": true
}
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model` | string | No* | Model to use (auto-selected if omitted) |
| `messages` | array | Yes | Conversation messages |
| `stream` | boolean | No | Enable streaming response |
| `temperature` | number | No | Sampling temperature |
| `max_tokens` | integer | No | Maximum tokens to generate |

*If `model` is omitted, the router selects from provider's `models` list.

**Response (Non-streaming):**
```json
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1686935002,
  "model": "gpt-4o-mini",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "Hello! How can I help you?"
    },
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 15,
    "total_tokens": 25
  }
}
```

**Response (Streaming):**

Server-Sent Events format:
```
data: {"id":"chatcmpl-abc123","choices":[{"delta":{"content":"Hello"}}]}

data: [DONE]
```

---

### Legacy Completions

```
POST /completions
```

Legacy completion endpoint (OpenAI-compatible). Proxied to upstream providers.

---

### Embeddings

```
POST /embeddings
```

Creates embeddings for the provided input text.

**Request Body:**
```json
{
  "model": "text-embedding-ada-002",
  "input": "Hello world"
}
```

**Response:**
```json
{
  "object": "list",
  "data": [{
    "object": "embedding",
    "index": 0,
    "embedding": [0.0023, -0.0045, ...]
  }],
  "model": "text-embedding-ada-002",
  "usage": {
    "prompt_tokens": 2,
    "total_tokens": 2
  }
}
```

---

### Fallback Proxy

```
ANY /{path}
```

Any unmatched path is proxied to the upstream provider. Useful for undocumented OpenAI endpoints.

---

## Routing Behavior

### Provider Selection

1. **Weighted Round-Robin**: Providers are selected based on configured `weight`
2. **Model Filtering**: Only providers with the requested model are considered
3. **Auto-Selection**: If `model` is omitted, selected from provider's `models` list

### Fallback Logic

When a provider returns:
- HTTP 5xx (server error)
- HTTP 429 (rate limited)

The router automatically retries with the next provider in the weighted pool.

---

## Error Responses

### 404 Not Found
```json
{
  "error": {
    "message": "Model not found",
    "type": "invalid_request_error"
  }
}
```

### 500 Internal Server Error
```json
{
  "error": {
    "message": "All providers failed",
    "type": "api_error"
  }
}
```

---

## Configuration Example

```toml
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

With this config:
- `gpt-4o-mini` requests go to primary 67% of time, backup 33%
- `gpt-4o` requests only go to primary (backup doesn't have this model)
- On primary failure, backup handles the request
