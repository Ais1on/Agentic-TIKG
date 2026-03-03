from __future__ import annotations

from typing import Protocol

from agentic_tikg.tools.base import tool


class GraphLookupBackend(Protocol):
    def check_entity_exists(self, entity_name: str, entity_type: str) -> dict:
        ...


_BACKEND: GraphLookupBackend | None = None


def configure_graph_lookup_backend(backend: GraphLookupBackend) -> None:
    global _BACKEND
    _BACKEND = backend


@tool("check_entity_exists")
def check_entity_exists(entity_name: str, entity_type: str) -> dict:
    """检查图谱中是否已存在同名或别名实体。"""
    if _BACKEND is not None:
        return _BACKEND.check_entity_exists(entity_name, entity_type)

    return {
        "entity_name": entity_name,
        "entity_type": entity_type,
        "exists": False,
        "matched_ids": [],
        "note": "no graph backend configured",
    }
