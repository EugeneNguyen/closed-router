FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml README.md /app/
COPY llm_router /app/llm_router

RUN pip install --no-cache-dir .

EXPOSE 2509

CMD ["llm-router", "--host", "0.0.0.0", "--port", "2509"]
