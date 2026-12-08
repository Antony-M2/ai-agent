import pytest

from email_triage.agent import EXAMPLE, SAMPLE_INBOX, build, fan_out, parse_eml, run


def test_parse_sample_inbox():
    emails = [parse_eml(p) for p in sorted(SAMPLE_INBOX.glob("*.eml"))]
    assert len(emails) == 5 and emails[1]["subject"] == "Charged twice for November"
    assert len(fan_out({})) == 5


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    out = run(EXAMPLE)
    assert "billing" in out and "newsletter" in out
