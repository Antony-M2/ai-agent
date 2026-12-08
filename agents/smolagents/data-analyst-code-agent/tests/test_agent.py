import pytest

from data_analyst_code_agent.agent import EXAMPLE, build, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    assert str(run(EXAMPLE)).strip()
