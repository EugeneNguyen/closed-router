from pathlib import Path

import tomli


def _int(value: object, default: int) -> int:
    if value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


DEFAULT_CONFIG_PATH = "llm_router.toml"


def load_config() -> dict:
    config_path = Path(DEFAULT_CONFIG_PATH)
    if not config_path.is_file():
        return {}
    with config_path.open("rb") as handle:
        return tomli.load(handle)


_config = load_config()
_router_config = _config.get("router", {})
_providers_config = _config.get("providers", [])

UPSTREAM_TIMEOUT = float(_router_config.get("upstream_timeout", 120))


def load_providers() -> list[dict]:
    providers: list[dict] = []
    for index, raw in enumerate(_providers_config, start=1):
        name = raw.get("name") or f"provider-{index}"
        providers.append(
            {
                "name": name,
                "type": raw.get("type", "openai"),
                "base_url": raw.get("base_url", "https://api.openai.com"),
                "api_key": raw.get("api_key"),
                "weight": _int(raw.get("weight"), 1),
                "models": raw.get("models", []),
            }
        )
    return providers
