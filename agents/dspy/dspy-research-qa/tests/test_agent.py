import dspy
import pytest

from dspy_research_qa.agent import DEVSET, EXAMPLE, answer_contains, build, evaluate, run


def test_build(dummy_key):
    program = build()
    assert {"search_wikipedia", "get_wikipedia_page"} <= set(program.tools)


def test_metric():
    gold = DEVSET[0]
    assert answer_contains(gold, dspy.Prediction(answer="Iron (Fe)"))
    assert not answer_contains(gold, dspy.Prediction(answer="Copper"))


@pytest.mark.llm
def test_run_live():
    assert "Bong" in run(EXAMPLE)


@pytest.mark.llm
def test_evaluate_live():
    assert evaluate() >= 60
