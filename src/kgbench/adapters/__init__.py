from __future__ import annotations

from .base import Adapter, Result


def make_adapter(cfg: dict) -> Adapter:
    kind = cfg["adapter"]
    if kind == "mock":
        from .mock import MockAdapter
        return MockAdapter(cfg)
    if kind == "anthropic":
        from .anthropic_adapter import AnthropicAdapter
        return AnthropicAdapter(cfg)
    if kind == "openai_compat":
        from .openai_compat import OpenAICompatAdapter
        return OpenAICompatAdapter(cfg)
    if kind == "landmark":
        from .landmark import LandmarkAdapter
        return LandmarkAdapter(cfg)
    if kind == "decisions":
        from .decisions import DecisionsAdapter
        return DecisionsAdapter(cfg)
    if kind == "gliner2":
        from .gliner2_adapter import GLiNER2Adapter
        return GLiNER2Adapter(cfg)
    if kind == "relex":
        from .relex_adapter import RelexAdapter
        return RelexAdapter(cfg)
    if kind == "gliformer":
        from .gliformer_adapter import GLiFormerAdapter
        return GLiFormerAdapter(cfg)
    if kind == "scaledown":
        from .scaledown_adapter import ScaleDownAdapter
        return ScaleDownAdapter(cfg)
    raise ValueError(f"unknown adapter '{kind}'")


__all__ = ["Adapter", "Result", "make_adapter"]
