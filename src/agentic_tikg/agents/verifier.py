from __future__ import annotations

from agentic_tikg.models import GraphSubgraph, GraphValidator, VerificationReport


class VerificationAgent:
    """Validate extraction output and produce deterministic error list."""

    def __init__(self) -> None:
        self.validator = GraphValidator()

    def run(self, subgraph: GraphSubgraph) -> VerificationReport:
        return self.validator.validate(subgraph)
