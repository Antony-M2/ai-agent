"""SQL Data Analyst - text-to-SQL with execution feedback and automatic repair.

Graph::

    START -> load_schema -> write_sql -> execute --(error & attempts<3)--> write_sql
                                              \\--(ok)--> answer -> END
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import langchain as lc
from sql_analyst.database import DEFAULT_DB, ensure_database, run_query, schema_description

AGENT = "sql-analyst"
EXAMPLE = "Which 3 product categories had the highest revenue in 2025, and what was each one's share?"
MAX_ATTEMPTS = 3


class SQLQuery(BaseModel):
    reasoning: str = Field(description="One or two sentences on how the query answers the question")
    sql: str = Field(description="A single SQLite SELECT statement")


class State(TypedDict, total=False):
    question: str
    db_path: str
    schema: str
    sql: str
    rows: list[Any]
    error: str | None
    attempts: int
    answer: str


def _cfg():
    return get_llm_config(AGENT, default_tier="fast")


def load_schema(state: State) -> State:
    path = ensure_database(Path(state.get("db_path") or DEFAULT_DB))
    return {"db_path": str(path), "schema": schema_description(path), "attempts": 0, "error": None}


def write_sql(state: State) -> State:
    feedback = ""
    if state.get("error"):
        feedback = f"\n\nYour previous query failed.\nQuery: {state['sql']}\nError: {state['error']}\nFix it."
    query = lc.structured_model(_cfg(), SQLQuery).invoke([
        SystemMessage(
            "You are a senior analyst writing SQLite. Revenue = quantity * unit_price * (1 - discount) over "
            "completed orders only. Use strftime('%Y', order_date) for years. Return one SELECT statement.\n\n"
            f"Schema:\n{state['schema']}"),
        HumanMessage(state["question"] + feedback),
    ])
    return {"sql": query.sql, "attempts": state.get("attempts", 0) + 1}


def execute(state: State) -> State:
    try:
        return {"rows": run_query(Path(state["db_path"]), state["sql"]), "error": None}
    except Exception as exc:  # sqlite3 errors and validation errors are fed back to the model
        return {"error": f"{type(exc).__name__}: {exc}", "rows": []}


def route(state: State) -> Literal["write_sql", "answer"]:
    return "write_sql" if state.get("error") and state["attempts"] < MAX_ATTEMPTS else "answer"


def answer(state: State) -> State:
    if state.get("error"):
        return {"answer": f"I could not answer after {MAX_ATTEMPTS} attempts. Last error: {state['error']}"}
    reply = lc.chat_model_resilient(_cfg()).invoke([
        SystemMessage("Answer the business question from the query result. Lead with the direct answer, "
                      "include the key numbers (rounded, with units), then show the SQL used in a code block."),
        HumanMessage(f"Question: {state['question']}\nSQL: {state['sql']}\nResult rows (first row = columns): "
                     f"{state['rows']}"),
    ])
    return {"answer": lc.text(reply)}


def build() -> Any:
    graph = StateGraph(State)
    for name, fn in [("load_schema", load_schema), ("write_sql", write_sql), ("execute", execute), ("answer", answer)]:
        graph.add_node(name, fn)
    graph.add_edge(START, "load_schema")
    graph.add_edge("load_schema", "write_sql")
    graph.add_edge("write_sql", "execute")
    graph.add_conditional_edges("execute", route)
    graph.add_edge("answer", END)
    return graph.compile(name=AGENT)


def run(prompt: str) -> str:
    return build().invoke({"question": prompt})["answer"]
