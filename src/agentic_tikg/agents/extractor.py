from __future__ import annotations

import re

from agentic_tikg.models import EntityType, GraphSubgraph, RelationshipType, STIXEntity, STIXRelationship
from agentic_tikg.models.pipeline import ExtractionPlan


class ExtractionAgent:
    """Heuristic extractor scaffold. Replace with LLM + tool-calling in production."""

    THREAT_ACTOR_CANDIDATES = ["Lazarus", "APT28", "APT29", "Sandworm", "FIN7"]

    def run(self, text: str, plan: ExtractionPlan) -> GraphSubgraph:
        entities: list[STIXEntity] = []
        relationships: list[STIXRelationship] = []
        entity_ids: set[str] = set()

        actor = self._extract_actor(text)
        if actor:
            actor_id = f"threat-actor--{actor.lower().replace(' ', '-') }"
            entities.append(
                STIXEntity(id=actor_id, type=EntityType.THREAT_ACTOR, name=actor, confidence=0.7)
            )
            entity_ids.add(actor_id)

        for cve in self._extract_cves(text):
            cve_id = f"vulnerability--{cve.lower()}"
            if cve_id not in entity_ids:
                entities.append(STIXEntity(id=cve_id, type=EntityType.VULNERABILITY, name=cve, confidence=0.85))
                entity_ids.add(cve_id)

            if actor:
                actor_id = f"threat-actor--{actor.lower().replace(' ', '-') }"
                relationships.append(
                    STIXRelationship(
                        source_id=actor_id,
                        source_type=EntityType.THREAT_ACTOR,
                        relation_type=RelationshipType.EXPLOITS,
                        target_id=cve_id,
                        target_type=EntityType.VULNERABILITY,
                        source_evidence=self._evidence_snippet(text, cve),
                        confidence=0.75,
                    )
                )

        for malware_name in self._extract_malware(text):
            malware_id = f"malware--{malware_name.lower().replace(' ', '-') }"
            if malware_id not in entity_ids:
                entities.append(STIXEntity(id=malware_id, type=EntityType.MALWARE, name=malware_name))
                entity_ids.add(malware_id)

            if actor:
                actor_id = f"threat-actor--{actor.lower().replace(' ', '-') }"
                relationships.append(
                    STIXRelationship(
                        source_id=actor_id,
                        source_type=EntityType.THREAT_ACTOR,
                        relation_type=RelationshipType.USES,
                        target_id=malware_id,
                        target_type=EntityType.MALWARE,
                        source_evidence=self._evidence_snippet(text, malware_name),
                    )
                )

        return GraphSubgraph(
            entities=entities,
            relationships=relationships,
            extraction_notes=f"report_type={plan.report_type}; tools={','.join(plan.required_tools)}",
        )

    def _extract_actor(self, text: str) -> str | None:
        for candidate in self.THREAT_ACTOR_CANDIDATES:
            if candidate.lower() in text.lower():
                return candidate
        return None

    def _extract_cves(self, text: str) -> list[str]:
        pattern = re.compile(r"CVE-\d{4}-\d{4,7}", re.IGNORECASE)
        return sorted(set(match.upper() for match in pattern.findall(text)))

    def _extract_malware(self, text: str) -> list[str]:
        pattern = re.compile(r"(?:malware|trojan|backdoor)\s+([A-Za-z0-9_-]{3,30})", re.IGNORECASE)
        return sorted(set(match for match in pattern.findall(text)))

    def _evidence_snippet(self, text: str, keyword: str, radius: int = 80) -> str:
        lower = text.lower()
        pos = lower.find(keyword.lower())
        if pos < 0:
            return text[: min(len(text), 160)]
        start = max(0, pos - radius)
        end = min(len(text), pos + len(keyword) + radius)
        return text[start:end].strip()
