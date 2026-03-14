# Project Documentation Index

> **Generated:** 2026-03-14  
> **Project:** closed-router  
> **Type:** Monolith (Backend API Gateway)

---

## Quick Reference

| Property | Value |
|----------|-------|
| **Primary Language** | Python 3.9+ |
| **Framework** | FastAPI |
| **Architecture** | API Gateway / Proxy |
| **Container Runtime** | Docker |

---

## Generated Documentation

- [Project Overview](./project-overview.md) - Executive summary and project purpose
- [Architecture](./architecture.md) - Technical architecture and design decisions
- [Source Tree Analysis](./source-tree-analysis.md) - Directory structure with annotations
- [API Contracts](./api-contracts.md) - API endpoints and request/response schemas
- [Development Guide](./development-guide.md) - Setup, build, and test instructions
- [Deployment Guide](./deployment-guide.md) - Docker and deployment configuration

---

## Existing Documentation

- [README.md](../README.md) - Project overview and usage instructions
- [Dockerfile](../Dockerfile) - Container build configuration
- [docker-compose.yml](../docker-compose.yml) - Docker orchestration
- [llm_router.toml](../llm_router.toml) - Application configuration

---

## Getting Started

```bash
# Install dependencies
pip install -e .

# Configure providers in llm_router.toml
# Run the server
llm-router --host 0.0.0.0 --port 2509
```

---

## AI Agent Entry Point

When working with AI agents on this project:

1. **For new features** → Start with `architecture.md` to understand the system
2. **For API changes** → Reference `api-contracts.md` for endpoint specs
3. **For deployment** → Check `deployment-guide.md` for container setup
4. **For code navigation** → Use `source-tree-analysis.md` to find relevant files
