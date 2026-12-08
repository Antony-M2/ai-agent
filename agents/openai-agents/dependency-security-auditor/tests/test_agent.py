import pytest

from agentkit.tools import parse_requirements
from dependency_security_auditor.agent import EXAMPLE, SAMPLE, AuditReport, build, run


def test_sample_parses():
    assert len([r for r in parse_requirements(SAMPLE.read_text()) if r["version"]]) == 5


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    report = run(EXAMPLE)
    assert isinstance(report, AuditReport) and any(f.vulnerability_ids for f in report.findings)
