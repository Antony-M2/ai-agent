import pytest

from pr_reviewer.agent import EXAMPLE, SKIP, build, parse_target, run


def test_parse_target():
    assert parse_target("octo/repo#12") == ("octo/repo", "pr", "12")
    assert parse_target("octo/repo@main...feature/x") == ("octo/repo", "compare", "main...feature/x")
    with pytest.raises(ValueError):
        parse_target("not a target")


def test_skip_generated_files():
    assert SKIP.search("uv.lock") and SKIP.search("web/app.min.js") and not SKIP.search("src/app.py")


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_run_live():
    assert "Decision" in run(EXAMPLE)
