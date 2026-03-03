from __future__ import annotations

from agentic_tikg.models.ontology import ALLOWED_RELATION_RULES
from agentic_tikg.tools.base import tool


@tool("query_schema_rules")
def query_schema_rules(entity_type: str = "", relation_type: str = "") -> dict:
    """按需查询本体规则，避免在 Prompt 中硬编码大段 schema。"""
    rules = []
    for source, relation, target in ALLOWED_RELATION_RULES:
        if entity_type and source.value != entity_type:
            continue
        if relation_type and relation.value != relation_type:
            continue
        rules.append(
            {
                "source_type": source.value,
                "relation_type": relation.value,
                "target_type": target.value,
            }
        )
    return {"count": len(rules), "rules": rules}
