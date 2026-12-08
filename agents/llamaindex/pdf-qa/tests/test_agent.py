import pytest

from pdf_qa.agent import EXAMPLE, load_pages, pdf_paths, run


def test_sample_pdf_pages():
    pages = load_pages(pdf_paths())
    assert len(pages) == 5
    assert pages[1].metadata == {"file": "sample-handbook.pdf", "page": 2}
    assert "45 days" in pages[1].text


@pytest.mark.llm
def test_run_live():
    answer = run(EXAMPLE)
    assert "45" in answer and "p.2" in answer
