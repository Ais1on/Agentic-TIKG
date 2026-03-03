from __future__ import annotations

from dataclasses import dataclass

from agentic_tikg.models import GraphSubgraph


@dataclass
class MetricResult:
    precision: float
    recall: float
    f1: float


def _safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def precision_recall(predicted: set[tuple], truth: set[tuple]) -> MetricResult:
    tp = len(predicted & truth)
    precision = _safe_div(tp, len(predicted))
    recall = _safe_div(tp, len(truth))
    f1 = _safe_div(2 * precision * recall, precision + recall) if (precision + recall) else 0.0
    return MetricResult(precision=precision, recall=recall, f1=f1)


def evaluate_subgraphs(predicted: GraphSubgraph, truth: GraphSubgraph) -> dict[str, MetricResult]:
    pred_entities = {(e.type.value, e.name.lower()) for e in predicted.entities}
    truth_entities = {(e.type.value, e.name.lower()) for e in truth.entities}

    pred_rels = {
        (r.source_type.value, r.relation_type.value, r.target_type.value, r.source_id, r.target_id)
        for r in predicted.relationships
    }
    truth_rels = {
        (r.source_type.value, r.relation_type.value, r.target_type.value, r.source_id, r.target_id)
        for r in truth.relationships
    }

    return {
        "entity": precision_recall(pred_entities, truth_entities),
        "relationship": precision_recall(pred_rels, truth_rels),
    }
