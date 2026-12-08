import pytest

from content_writer_crew.agent import EXAMPLE, build, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    assert str(run(EXAMPLE)).strip()
