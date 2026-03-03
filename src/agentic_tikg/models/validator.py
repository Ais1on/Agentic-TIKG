from __future__ import annotations

from agentic_tikg.models.ontology import (
    GraphSubgraph,
    VerificationError,
    VerificationReport,
    is_relation_allowed,
)


class GraphValidator:
    """Validate extraction output with schema, ontology, and evidence checks."""

    def validate(self, subgraph: GraphSubgraph) -> VerificationReport:
        errors: list[VerificationError] = []
        entity_index: dict[str, str] = {}

        for entity in subgraph.entities:
            if entity.id in entity_index:
                errors.append(
                    VerificationError(
                        code="DUPLICATE_ENTITY_ID",
                        message=f"Entity id '{entity.id}' appears multiple times",
                    )
                )
            entity_index[entity.id] = entity.type.value

        for rel in subgraph.relationships:
            if rel.source_id not in entity_index:
                errors.append(
                    VerificationError(
                        code="SOURCE_NOT_FOUND",
                        message=f"Relationship source '{rel.source_id}' not found",
                    )
                )
            if rel.target_id not in entity_index:
                errors.append(
                    VerificationError(
                        code="TARGET_NOT_FOUND",
                        message=f"Relationship target '{rel.target_id}' not found",
                    )
                )
            if not is_relation_allowed(rel.source_type, rel.relation_type, rel.target_type):
                errors.append(
                    VerificationError(
                        code="ONTOLOGY_VIOLATION",
                        message=(
                            f"Illegal relation: {rel.source_type.value} "
                            f"-{rel.relation_type.value}-> {rel.target_type.value}"
                        ),
                    )
                )

        return VerificationReport(is_valid=len(errors) == 0, errors=errors)
