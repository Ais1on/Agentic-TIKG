from agentic_tikg.agents import ExtractionAgent, PlannerAgent, VerificationAgent
from agentic_tikg.models import EntityType, GraphSubgraph, RelationshipType, STIXEntity, STIXRelationship
from agentic_tikg.workflow import TikgWorkflow


class BrokenExtractor(ExtractionAgent):
    def run(self, text, plan):  # type: ignore[override]
        return GraphSubgraph(
            entities=[
                STIXEntity(id="v1", type=EntityType.VULNERABILITY, name="CVE-2024-1111"),
                STIXEntity(id="ta1", type=EntityType.THREAT_ACTOR, name="Lazarus"),
            ],
            relationships=[
                STIXRelationship(
                    source_id="v1",
                    source_type=EntityType.VULNERABILITY,
                    relation_type=RelationshipType.EXPLOITS,
                    target_id="ta1",
                    target_type=EntityType.THREAT_ACTOR,
                    source_evidence="bad edge",
                )
            ],
        )


def test_workflow_success_local() -> None:
    wf = TikgWorkflow(max_iterations=2)
    state = wf.run(
        text="Lazarus exploited CVE-2024-12345 and deployed malware BeaconX.",
        prefer_langgraph=False,
    )

    assert state["status"] == "succeeded"
    assert state["iteration_count"] >= 1
    assert state["extracted_graph"].entities


def test_workflow_max_iteration_on_invalid_output() -> None:
    wf = TikgWorkflow(
        planner=PlannerAgent(),
        extractor=BrokenExtractor(),
        verifier=VerificationAgent(),
        max_iterations=2,
    )
    state = wf.run(text="irrelevant", prefer_langgraph=False)

    assert state["status"] == "max_iterations_exceeded"
    assert state["validation_errors"]
