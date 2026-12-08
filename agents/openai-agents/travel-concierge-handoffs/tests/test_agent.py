import pytest

from travel_concierge_handoffs.agent import EXAMPLE, build, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    assert str(run(EXAMPLE)).strip()
