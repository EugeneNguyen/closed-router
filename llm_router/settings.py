from pathlib import Path

import tomli


DEFAULT_CONFIG_PATH = "llm_router.toml"


def load_config() -> dict:
    config_path = Path(DEFAULT_CONFIG_PATH)
    if not config_path.is_file():
        return {}
    with config_path.open("rb") as handle:
        return tomli.load(handle)


_config = load_config()
_openai_config = _config.get("openai", {})
_router_config = _config.get("router", {})

OPENAI_BASE_URL = _openai_config.get("base_url", "https://api.openai.com")
OPENAI_API_KEY = _openai_config.get("api_key")
UPSTREAM_TIMEOUT = float(_router_config.get("upstream_timeout", 120))
