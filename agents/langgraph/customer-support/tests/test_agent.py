import pytest

from customer_support import store
from customer_support.agent import EXAMPLE, after_classify, build, lookup_order, run, search_policy


def test_store(tmp_path, monkeypatch):
    db = store.ensure_orders(tmp_path / "o.db")
    assert store.get_order(1003, db)["status"] == "processing"
    assert "30 days" in store.search_policies("can I return an item")[0]


def test_tools_and_routing():
    assert lookup_order.invoke({"order_id": 999999})["error"]
    assert any("Refunds" in s or "refund" in s for s in search_policy.invoke({"question": "refund approval"}))
    assert after_classify({"triage": {"escalate": True}}) == "handoff"


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    out = run(EXAMPLE)
    assert "1003" in out or "processing" in out.lower()
