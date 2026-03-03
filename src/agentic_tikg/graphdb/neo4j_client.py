from __future__ import annotations

from typing import Any


class Neo4jClient:
    def __init__(self, uri: str, user: str, password: str, database: str = "neo4j") -> None:
        self.database = database
        self._driver = None
        try:
            from neo4j import GraphDatabase
        except ImportError as exc:
            raise RuntimeError("neo4j driver not installed: pip install neo4j") from exc

        self._driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self) -> None:
        if self._driver is not None:
            self._driver.close()

    def run_query(self, query: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        if self._driver is None:
            raise RuntimeError("Neo4j client is not initialized")

        with self._driver.session(database=self.database) as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

    def check_entity_exists(self, entity_name: str, entity_type: str) -> dict:
        query = (
            "MATCH (n {type: $entity_type}) "
            "WHERE toLower(n.name) = toLower($entity_name) "
            "   OR any(alias IN coalesce(n.aliases, []) WHERE toLower(alias) = toLower($entity_name)) "
            "RETURN n.id AS id LIMIT 5"
        )
        rows = self.run_query(query, {"entity_name": entity_name, "entity_type": entity_type})
        return {
            "entity_name": entity_name,
            "entity_type": entity_type,
            "exists": len(rows) > 0,
            "matched_ids": [row["id"] for row in rows],
        }
