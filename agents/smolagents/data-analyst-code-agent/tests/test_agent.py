import pytest

from data_analyst_code_agent.agent import EXAMPLE, build, load_frame, run


def test_build(dummy_key):
    assert build() is not None


def test_sample_data():
    df = load_frame()
    assert len(df) == 4000
    assert {"region", "order_value", "order_date"} <= set(df.columns)
    assert (df["order_value"] > 0).all()


@pytest.mark.llm
def test_run_live():
    assert "North America" in run(EXAMPLE)
