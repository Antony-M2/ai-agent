import pytest

from dependency_upgrade_advisor.agent import EXAMPLE, build, bump_kind, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.parametrize(("cur", "new", "kind"), [
    ("1.2.3", "1.2.3", "none"), ("1.2.3", "1.2.9", "patch"), ("1.2.3", "1.5.0", "minor"),
    ("1.2.3", "2.0.0", "major"), ("0.110.0", "0.120.1", "major"),
])
def test_bump_kind(cur, new, kind):
    assert bump_kind(cur, new) == kind


@pytest.mark.llm
def test_run_live():
    assert run(EXAMPLE).upgrades
