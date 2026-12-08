import pytest

from sql_analyst.agent import EXAMPLE, build, route, run
from sql_analyst.database import ensure_database, run_query


def test_database_and_readonly_guard(tmp_path):
    db = ensure_database(tmp_path / "s.db")
    rows = run_query(db, "SELECT COUNT(*) AS n FROM orders")
    assert rows[0] == ("n",) and rows[1][0] == 3000
    with pytest.raises(ValueError):
        run_query(db, "DELETE FROM orders")
    with pytest.raises(ValueError):
        run_query(db, "SELECT 1; DROP TABLE orders")


def test_repair_routing():
    assert route({"error": "no such column", "attempts": 1}) == "write_sql"
    assert route({"error": "no such column", "attempts": 3}) == "answer"
    assert route({"error": None, "attempts": 1}) == "answer"


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    out = run(EXAMPLE)
    assert "SELECT" in out.upper() and "%" in out
