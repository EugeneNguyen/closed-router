import json
from typing import AsyncIterator, Iterable

import httpcore
import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse

from llm_router.router import Provider, RouterState
from llm_router.settings import UPSTREAM_TIMEOUT, load_providers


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


def build_upstream_headers(request: Request, api_key: str | None) -> dict:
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

    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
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


def parse_json_body(body: bytes) -> dict | None:
    if not body:
        return None
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return None
    if isinstance(payload, dict):
        return payload
    return None


def normalize_payload(payload: dict) -> dict:
    if "max_tokens" in payload and "max_completion_tokens" not in payload:
        payload["max_completion_tokens"] = payload.pop("max_tokens")
    return payload


def is_stream_request(payload: dict | None) -> bool:
    if not payload:
        return False
    return payload.get("stream") is True


router_state = RouterState(
    providers=[
        Provider(
            name=provider["name"],
            provider_type=provider["type"],
            base_url=provider["base_url"],
            api_key=provider["api_key"],
            weight=provider["weight"],
            models=provider["models"],
        )
        for provider in load_providers()
    ]
)


def apply_model(payload: dict | None, provider: Provider) -> dict | None:
    if payload is None:
        return None
    if payload.get("model"):
        return payload
    model = provider.next_model()
    if model:
        payload["model"] = model
    return payload


def should_fallback(status_code: int) -> bool:
    return status_code >= 500 or status_code == 429


async def proxy_request(request: Request, upstream_path: str) -> Response:
    if not router_state.providers:
        return Response(
            content=b"No providers configured.",
            status_code=500,
            media_type="text/plain",
        )
    body = await request.body()
    payload = parse_json_body(body)
    if payload is not None:
        payload = normalize_payload(payload)
    method = request.method.upper()
    url_path = f"/v1/{upstream_path}"

    for provider in router_state.ordered_providers():
        attempt_payload = payload.copy() if payload is not None else None
        attempt_payload = apply_model(attempt_payload, provider)
        if attempt_payload is not None:
            body = json.dumps(attempt_payload).encode("utf-8")
        headers = build_upstream_headers(request, provider.api_key)

        async with httpx.AsyncClient(base_url=provider.base_url, timeout=UPSTREAM_TIMEOUT) as client:
            req = client.build_request(
                method,
                url_path,
                params=request.query_params,
                headers=headers,
                content=body,
            )

            try:
                if is_stream_request(payload):
                    upstream = await client.send(req, stream=True)
                    if should_fallback(upstream.status_code):
                        await upstream.aclose()
                        continue
                    stream_headers = filter_response_headers(upstream.headers.items())

                    async def stream_body() -> AsyncIterator[bytes]:
                        try:
                            async for chunk in upstream.aiter_bytes():
                                yield chunk
                        except (httpx.ReadError, httpcore.ReadError):
                            return
                        finally:
                            await upstream.aclose()

                    return StreamingResponse(
                        stream_body(),
                        status_code=upstream.status_code,
                        headers=stream_headers,
                    )

                upstream = await client.send(req)
                if should_fallback(upstream.status_code):
                    continue
                response_headers = filter_response_headers(upstream.headers.items())
                return Response(
                    content=upstream.content,
                    status_code=upstream.status_code,
                    headers=response_headers,
                    media_type=upstream.headers.get("content-type"),
                )
            except httpx.RequestError:
                continue

    return Response(
        content=b"All providers failed.",
        status_code=502,
        media_type="text/plain",
    )


@app.get("/models")
async def list_models(request: Request) -> Response:
    return await proxy_request(request, "models")


@app.post("/chat/completions")
async def chat_completions(request: Request) -> Response:
    return await proxy_request(request, "chat/completions")


@app.post("/completions")
async def completions(request: Request) -> Response:
    return await proxy_request(request, "completions")


@app.post("/embeddings")
async def embeddings(request: Request) -> Response:
    return await proxy_request(request, "embeddings")


@app.api_route("/{upstream_path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def fallback(request: Request, upstream_path: str) -> Response:
    return await proxy_request(request, upstream_path)
