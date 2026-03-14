# Project Overview

> **Generated:** 2026-03-14

---

## Executive Summary

**closed-router** is an OpenAI-compatible LLM router/proxy that consolidates multiple upstream LLM providers into a single local endpoint. It implements intelligent load balancing with automatic fallback handling, making it ideal for production workloads requiring high availability.

---

## Purpose

This project serves as an API gateway that:
- Provides a unified OpenAI-compatible interface
- Routes requests across multiple LLM providers
- Implements weighted round-robin load balancing
- Handles automatic fallback on provider failures (5xx, 429)
- Supports streaming responses for chat completions

---

## Tech Stack

| Category | Technology | Version |
|----------|------------|---------|
| Language | Python | ≥3.9 |
| Web Framework | FastAPI | ≥0.110 |
| HTTP Client | httpx | ≥0.27 |
| ASGI Server | Uvicorn | ≥0.24 |
| Config Parser | tomli | ≥2.0 |
| Containerization | Docker | - |

---

## Architecture Type

**API Gateway Pattern** - Acts as a reverse proxy to upstream LLM providers with:
- Single entry point for multiple backends
- Request routing and load balancing
- Protocol translation (OpenAI-compatible)
- Fault tolerance with fallback handling

---

## Repository Structure

- **Type:** Monolith
- **Parts:** 1 (single cohesive codebase)
- **Primary Module:** `llm_router/`

---

## Key Features

1. **Weighted Round-Robin** - Distributes load based on provider weights
2. **Automatic Fallback** - Switches to next provider on 5xx/429 errors
3. **OpenAI Compatible** - Drop-in replacement for OpenAI API
4. **Streaming Support** - Real-time response streaming for chat
5. **Docker Ready** - Containerized for easy deployment

---

## Related Documentation

- [Architecture](./architecture.md) - Technical details
- [API Contracts](./api-contracts.md) - Endpoint specifications
- [Development Guide](./development-guide.md) - Setup instructions
- [Deployment Guide](./deployment-guide.md) - Docker deployment
