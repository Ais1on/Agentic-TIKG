from __future__ import annotations

from typing import TypedDict

from agentic_tikg.models import ExtractionPlan, GraphSubgraph


class WorkflowState(TypedDict, total=False):
    current_text: str
    plan: ExtractionPlan
    extracted_graph: GraphSubgraph
    validation_errors: list[str]
    iteration_count: int
    status: str
