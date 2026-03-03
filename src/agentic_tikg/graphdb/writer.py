from __future__ import annotations

from agentic_tikg.models import GraphSubgraph

from .neo4j_client import Neo4jClient


class GraphWriter:
    def __init__(self, client: Neo4jClient) -> None:
        self.client = client

    def create_base_constraints(self) -> None:
        statements = [
            "CREATE CONSTRAINT tikg_entity_id IF NOT EXISTS FOR (n:Entity) REQUIRE n.id IS UNIQUE",
            "CREATE INDEX tikg_entity_name IF NOT EXISTS FOR (n:Entity) ON (n.name)",
        ]
        for stmt in statements:
            self.client.run_query(stmt)

    def merge_subgraph(self, subgraph: GraphSubgraph) -> None:
        for entity in subgraph.entities:
            query = (
                "MERGE (n:Entity {id: $id}) "
                "SET n.type = $type, n.name = $name, n.aliases = $aliases, "
                "    n.description = $description, n.confidence = $confidence, "
                "    n.external_references = $external_references"
            )
            self.client.run_query(
                query,
                {
                    "id": entity.id,
                    "type": entity.type.value,
                    "name": entity.name,
                    "aliases": entity.aliases,
                    "description": entity.description,
                    "confidence": entity.confidence,
                    "external_references": entity.external_references,
                },
            )

        for rel in subgraph.relationships:
            rel_type = rel.relation_type.value.replace("-", "_").upper()
            query = (
                f"MATCH (s:Entity {{id: $source_id}}), (t:Entity {{id: $target_id}}) "
                f"MERGE (s)-[r:{rel_type}]->(t) "
                "SET r.source_evidence = $source_evidence, r.confidence = $confidence"
            )
            self.client.run_query(
                query,
                {
                    "source_id": rel.source_id,
                    "target_id": rel.target_id,
                    "source_evidence": rel.source_evidence,
                    "confidence": rel.confidence,
                },
            )
