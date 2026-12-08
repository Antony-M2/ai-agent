"""DSPy ReAct Research Q&A - a declarative DSPy program (Signature + ReAct) grounded in Wikipedia, with a small
labelled dev set and a metric so it can be evaluated (``uv run dspy-research-qa-eval``) and later optimised with a
DSPy optimizer instead of hand-tuning prompt strings."""

from __future__ import annotations

import dspy

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import get_wikipedia_page, safe_tools, search_wikipedia

AGENT = "dspy-research-qa"
EXAMPLE = "Who directed the film that won the Academy Award for Best Picture in 2020?"


class ResearchQA(dspy.Signature):
    """Answer the question using Wikipedia. Multi-hop questions need several searches. Give a short answer."""

    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="A short factual answer (a name, number, place or short phrase)")
    source_url: str = dspy.OutputField(desc="URL of the Wikipedia page that supports the answer")


DEVSET = [
    dspy.Example(question="Which chemical element has atomic number 26?", answer="iron"),
    dspy.Example(question="Who wrote the novel that the film Blade Runner (1982) is based on?",
                 answer="Philip K. Dick"),
    dspy.Example(question="What is the highest mountain in Africa?", answer="Kilimanjaro"),
    dspy.Example(question="In which city is the headquarters of the company that makes the PlayStation?",
                 answer="Tokyo"),
    dspy.Example(question="What year was the programming language created by Guido van Rossum first released?",
                 answer="1991"),
]
DEVSET = [ex.with_inputs("question") for ex in DEVSET]


def answer_contains(example: dspy.Example, prediction: dspy.Prediction, trace: object = None) -> bool:
    """Metric: the gold answer appears in the predicted answer (case-insensitive)."""
    return example.answer.lower() in str(prediction.answer).lower()


def configure() -> None:
    dspy.configure(lm=lb.dspy_lm(get_llm_config(AGENT, default_tier="fast")))


def build() -> dspy.ReAct:
    configure()
    return dspy.ReAct(ResearchQA, tools=[dspy.Tool(fn) for fn in safe_tools(search_wikipedia, get_wikipedia_page)],
                      max_iters=6)


def run(prompt: str) -> str:
    prediction = build()(question=prompt)
    return f"{prediction.answer}\n\nSource: {prediction.source_url}"


def evaluate() -> float:
    """Score the program on the dev set (percentage of answers containing the gold answer)."""
    program = build()
    result = dspy.Evaluate(devset=DEVSET, metric=answer_contains, num_threads=1, display_progress=True)(program)
    return float(result.score)


def evaluate_cli() -> None:
    from agentkit.runtime import setup_logging

    setup_logging()
    print(f"dev-set score: {evaluate():.1f}%")
