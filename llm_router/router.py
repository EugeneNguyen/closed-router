from dataclasses import dataclass, field
from typing import Iterable


@dataclass
class Provider:
    name: str
    provider_type: str
    base_url: str
    api_key: str | None
    weight: int
    models: list[str]
    current_weight: int = 0
    model_index: int = 0

    def next_model(self) -> str | None:
        if not self.models:
            return None
        model = self.models[self.model_index % len(self.models)]
        self.model_index = (self.model_index + 1) % len(self.models)
        return model


@dataclass
class RouterState:
    providers: list[Provider]
    total_weight: int = field(init=False)

    def __post_init__(self) -> None:
        self.total_weight = sum(p.weight for p in self.providers) or 1

    def select_provider(self) -> Provider:
        selected = self.providers[0]
        for provider in self.providers:
            provider.current_weight += provider.weight
            if provider.current_weight > selected.current_weight:
                selected = provider
        selected.current_weight -= self.total_weight
        return selected

    def ordered_providers(self) -> Iterable[Provider]:
        seen: set[str] = set()
        attempts = 0
        max_attempts = len(self.providers) * 3
        while len(seen) < len(self.providers) and attempts < max_attempts:
            provider = self.select_provider()
            attempts += 1
            if provider.name in seen:
                continue
            seen.add(provider.name)
            yield provider
