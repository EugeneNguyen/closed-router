import argparse

import uvicorn


def run() -> None:
    parser = argparse.ArgumentParser(description="Run the LLM router server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", default=2509, type=int)
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()

    uvicorn.run(
        "llm_router.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    run()
