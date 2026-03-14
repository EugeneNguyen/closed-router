# Deployment Guide

> **Generated:** 2026-03-14

---

## Overview

closed-router is deployed as a Docker container for production use. This guide covers containerized deployment options.

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Docker | Latest | Container runtime |
| Docker Compose | Latest | Optional orchestration |

---

## Quick Start

### Docker Run

```bash
# Build image
docker build -t llm-router .

# Run container
docker run --rm -p 2509:2509 \
  -v ./llm_router.toml:/app/llm_router.toml:ro \
  llm-router
```

### Docker Compose

```bash
# Start services
docker compose up --build

# Run in background
docker compose up -d --build

# Stop services
docker compose down
```

---

## Configuration

### Volume Mounts

Mount your configuration file into the container:

```bash
docker run -p 2509:2509 \
  -v /path/to/llm_router.toml:/app/llm_router.toml:ro \
  llm-router
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PYTHONDONTWRITEBYTECODE` | 1 | Disable bytecode compilation |
| `PYTHONUNBUFFERED` | 1 | Unbuffered output |

---

## Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml README.md /app/
COPY llm_router /app/llm_router

RUN pip install --no-cache-dir .

EXPOSE 2509

CMD ["llm-router", "--host", "0.0.0.0", "--port", "2509"]
```

---

## Docker Compose Configuration

```yaml
services:
  llm-router:
    build: .
    ports:
      - "2509:2509"
    volumes:
      - ./llm_router.toml:/app/llm_router.toml:ro
```

---

## Production Deployment

### Resource Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 0.5 core | 1 core |
| Memory | 256MB | 512MB |
| Storage | 100MB | 200MB |

### Scaling

For high availability:

1. **Horizontal Scaling**
   ```bash
   # Multiple instances behind load balancer
   docker compose up --scale llm-router=3
   ```

2. **Load Balancer**
   - Use nginx, HAProxy, or cloud LB
   - Route to multiple router instances
   - Health check on `/models`

### Health Check

```bash
# Container health check
curl http://localhost:2509/models

# Expected: 200 OK with model list
```

---

## Cloud Deployment

### AWS ECS

```json
{
  "family": "llm-router",
  "containerDefinitions": [{
    "name": "llm-router",
    "image": "your-registry/llm-router:latest",
    "portMappings": [{
      "containerPort": 2509,
      "protocol": "tcp"
    }],
    "mountPoints": [{
      "sourceVolume": "config",
      "containerPath": "/app/llm_router.toml",
      "readOnly": true
    }]
  }]
}
```

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: llm-router
spec:
  replicas: 2
  selector:
    matchLabels:
      app: llm-router
  template:
    metadata:
      labels:
        app: llm-router
    spec:
      containers:
      - name: llm-router
        image: llm-router:latest
        ports:
        - containerPort: 2509
        volumeMounts:
        - name: config
          mountPath: /app/llm_router.toml
          subPath: llm_router.toml
          readOnly: true
      volumes:
      - name: config
        configMap:
          name: llm-router-config
```

---

## Security Considerations

### API Keys

- Store API keys securely (not in image)
- Use secrets management (Docker secrets, Kubernetes secrets, AWS Secrets Manager)
- Mount configuration read-only

### Network

- Run behind reverse proxy for TLS
- Restrict access with network policies
- Use internal network for provider communication

### Example with nginx TLS

```nginx
server {
    listen 443 ssl;
    server_name api.example.com;

    ssl_certificate /etc/ssl/cert.pem;
    ssl_certificate_key /etc/ssl/key.pem;

    location / {
        proxy_pass http://llm-router:2509;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Monitoring

### Logs

```bash
# View container logs
docker compose logs -f llm-router

# Export logs
docker compose logs llm-router > router.log
```

### Metrics

Add Prometheus metrics endpoint (future enhancement):

```python
# In app.py
from prometheus_fastapi_instrumentator import Instrumentator
Instrumentator().instrument(app).expose(app)
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker compose logs llm-router

# Verify config
docker run --rm -v ./llm_router.toml:/app/llm_router.toml llm-router cat /app/llm_router.toml
```

### Connection Refused

- Verify port mapping: `-p 2509:2509`
- Check host binding: `--host 0.0.0.0`
- Ensure firewall allows port

### Provider Timeouts

- Increase `upstream_timeout` in config
- Check network connectivity to upstream
- Verify API key validity
