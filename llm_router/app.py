import json
from typing import Iterable

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask

from llm_router.settings import OPENAI_API_KEY, OPENAI_BASE_URL, UPSTREAM_TIMEOUT


app = FastAPI(title="LLM Router", version="0.1.0")

IGNORED_RESPONSE_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
}


def build_upstream_headers(request: Request) -> dict:
    headers = {
        "User-Agent": "llm-router/0.1.0",
        "Content-Type": "application/json",
    }
    org = request.headers.get("openai-organization")
    project = request.headers.get("openai-project")
    if org:
        headers["OpenAI-Organization"] = org
    if project:
        headers["OpenAI-Project"] = project

    if OPENAI_API_KEY:
        headers["Authorization"] = f"Bearer {OPENAI_API_KEY}"
    else:
        auth = request.headers.get("authorization")
        if auth:
            headers["Authorization"] = auth

    return headers


def filter_response_headers(headers: Iterable[tuple]) -> dict:
    return {
        key: value
        for key, value in headers
        if key.lower() not in IGNORED_RESPONSE_HEADERS
    }


def is_stream_request(body: bytes) -> bool:
    if not body:
        return False
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return False
    if isinstance(payload, dict):
        return payload.get("stream") is True
    return False


async def proxy_request(request: Request, upstream_path: str) -> Response:
    body = await request.body()
    headers = build_upstream_headers(request)
    method = request.method.upper()
    url_path = f"/v1/{upstream_path}"

    async with httpx.AsyncClient(base_url=OPENAI_BASE_URL, timeout=UPSTREAM_TIMEOUT) as client:
        req = client.build_request(
            method,
            url_path,
            params=request.query_params,
            headers=headers,
            content=body,
        )

        if is_stream_request(body):
            upstream = await client.send(req, stream=True)
            stream_headers = filter_response_headers(upstream.headers.items())
            return StreamingResponse(
                upstream.aiter_bytes(),
                status_code=upstream.status_code,
                headers=stream_headers,
                background=BackgroundTask(upstream.aclose),
            )

        upstream = await client.send(req)
        response_headers = filter_response_headers(upstream.headers.items())
        return Response(
            content=upstream.content,
            status_code=upstream.status_code,
            headers=response_headers,
            media_type=upstream.headers.get("content-type"),
        )


@app.get("/v1/models")
async def list_models(request: Request) -> Response:
    return await proxy_request(request, "models")


@app.post("/v1/chat/completions")
async def chat_completions(request: Request) -> Response:
    return await proxy_request(request, "chat/completions")


@app.post("/v1/completions")
async def completions(request: Request) -> Response:
    return await proxy_request(request, "completions")


@app.post("/v1/embeddings")
async def embeddings(request: Request) -> Response:
    return await proxy_request(request, "embeddings")


@app.api_route("/v1/{upstream_path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def fallback(request: Request, upstream_path: str) -> Response:
    return await proxy_request(request, upstream_path)
