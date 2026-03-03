from __future__ import annotations

from typing import Any, Callable

from agentic_tikg.agents import ExtractionAgent, PlannerAgent, VerificationAgent
from agentic_tikg.models import GraphSubgraph
from agentic_tikg.workflow.state import WorkflowState


class LocalIterativeWorkflow:
    """Deterministic iterative executor used when LangGraph is unavailable."""

    def __init__(
        self,
        planner: PlannerAgent,
        extractor: ExtractionAgent,
        verifier: VerificationAgent,
        max_iterations: int = 3,
    ) -> None:
        self.planner = planner
        self.extractor = extractor
        self.verifier = verifier
        self.max_iterations = max_iterations

    def run(self, text: str) -> WorkflowState:
        state: WorkflowState = {
            "current_text": text,
            "validation_errors": [],
            "iteration_count": 0,
            "status": "running",
        }
        plan = self.planner.run(text)
        state["plan"] = plan

        last_graph = GraphSubgraph()
        while state["iteration_count"] < self.max_iterations:
            state["iteration_count"] += 1
            last_graph = self.extractor.run(state["current_text"], plan)
            report = self.verifier.run(last_graph)
            state["extracted_graph"] = last_graph

            if report.is_valid:
                state["validation_errors"] = []
                state["status"] = "succeeded"
                return state

            state["validation_errors"] = [f"{item.code}: {item.message}" for item in report.errors]

        state["status"] = "max_iterations_exceeded"
        state["extracted_graph"] = last_graph
        return state


def _build_langgraph_executor(
    planner: PlannerAgent,
    extractor: ExtractionAgent,
    verifier: VerificationAgent,
    max_iterations: int,
) -> Callable[[str], WorkflowState] | None:
    try:
        from langgraph.graph import END, StateGraph
    except ImportError:
        return None

    def plan_node(state: WorkflowState) -> WorkflowState:
        return {"plan": planner.run(state["current_text"])}

    def extract_node(state: WorkflowState) -> WorkflowState:
        iter_count = state.get("iteration_count", 0) + 1
        extracted = extractor.run(state["current_text"], state["plan"])
        return {"extracted_graph": extracted, "iteration_count": iter_count}

    def verify_node(state: WorkflowState) -> WorkflowState:
        report = verifier.run(state["extracted_graph"])
        errors = [f"{item.code}: {item.message}" for item in report.errors]
        return {
            "validation_errors": errors,
            "status": "succeeded" if report.is_valid else "running",
        }

    def route(state: WorkflowState) -> str:
        if not state.get("validation_errors"):
            return "end"
        if state.get("iteration_count", 0) >= max_iterations:
            return "end"
        return "retry"

    graph = StateGraph(WorkflowState)
    graph.add_node("plan", plan_node)
    graph.add_node("extract", extract_node)
    graph.add_node("verify", verify_node)

    graph.set_entry_point("plan")
    graph.add_edge("plan", "extract")
    graph.add_edge("extract", "verify")
    graph.add_conditional_edges("verify", route, {"retry": "extract", "end": END})

    app = graph.compile()

    def invoke(text: str) -> WorkflowState:
        result = app.invoke({
            "current_text": text,
            "iteration_count": 0,
            "validation_errors": [],
            "status": "running",
        })
        if result.get("validation_errors") and result.get("iteration_count", 0) >= max_iterations:
            result["status"] = "max_iterations_exceeded"
        return result

    return invoke


class TikgWorkflow:
    """Facade that prefers LangGraph and falls back to local loop."""

    def __init__(
        self,
        planner: PlannerAgent | None = None,
        extractor: ExtractionAgent | None = None,
        verifier: VerificationAgent | None = None,
        max_iterations: int = 3,
    ) -> None:
        self.planner = planner or PlannerAgent()
        self.extractor = extractor or ExtractionAgent()
        self.verifier = verifier or VerificationAgent()
        self.max_iterations = max_iterations

        self._langgraph_executor = _build_langgraph_executor(
            planner=self.planner,
            extractor=self.extractor,
            verifier=self.verifier,
            max_iterations=max_iterations,
        )
        self._local_executor = LocalIterativeWorkflow(
            planner=self.planner,
            extractor=self.extractor,
            verifier=self.verifier,
            max_iterations=max_iterations,
        )

    def run(self, text: str, prefer_langgraph: bool = True) -> WorkflowState:
        if prefer_langgraph and self._langgraph_executor is not None:
            return self._langgraph_executor(text)
        return self._local_executor.run(text)


def format_state_as_dict(state: WorkflowState) -> dict[str, Any]:
    graph = state.get("extracted_graph")
    return {
        "status": state.get("status", "unknown"),
        "iteration_count": state.get("iteration_count", 0),
        "validation_errors": state.get("validation_errors", []),
        "plan": state.get("plan").model_dump() if state.get("plan") else None,
        "extracted_graph": graph.model_dump() if graph else None,
    }
