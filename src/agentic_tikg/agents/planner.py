from __future__ import annotations

from agentic_tikg.models import ExtractionPlan


class PlannerAgent:
    """Create a structured extraction strategy from raw text."""

    def run(self, text: str) -> ExtractionPlan:
        lower = text.lower()
        focus_entities: list[str] = ["ThreatActor", "Malware", "Vulnerability", "Indicator"]
        required_tools: list[str] = ["query_schema_rules", "check_entity_exists"]
        report_type = "general"

        if "cve-" in lower:
            required_tools.append("search_mitre_attack")
            report_type = "vulnerability-centric"
        if any(token in lower for token in ["hash", "sha256", "ip", "domain"]):
            required_tools.append("search_virustotal")
            report_type = "ioc-centric"

        notes = (
            "Prioritize high-precision extraction. Reject unsupported edges and keep source evidence for each relation."
        )
        return ExtractionPlan(
            report_type=report_type,
            focus_entities=focus_entities,
            required_tools=sorted(set(required_tools)),
            strategy_notes=notes,
        )
