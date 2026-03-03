from agentic_tikg.evaluation import precision_recall


def test_precision_recall_basic() -> None:
    predicted = {("a",), ("b",), ("c",)}
    truth = {("b",), ("c",), ("d",)}
    result = precision_recall(predicted, truth)

    assert round(result.precision, 4) == 0.6667
    assert round(result.recall, 4) == 0.6667
    assert round(result.f1, 4) == 0.6667
