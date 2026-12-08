import pytest

from web_extractor.agent import EXAMPLE, PageRecord, build, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    record = run(EXAMPLE)
    assert isinstance(record, PageRecord) and "Python" in record.entity
