import pytest

from adk_content_pipeline.agent import EXAMPLE, build, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    assert str(run(EXAMPLE)).strip()
