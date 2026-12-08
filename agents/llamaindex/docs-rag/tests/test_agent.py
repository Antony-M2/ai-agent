import pytest

from docs_rag.agent import EXAMPLE, corpus_files, fingerprint, load_documents, run


def test_corpus_found():
    files = corpus_files()
    assert files and all(f.suffix == ".md" for f in files)
    docs = load_documents(files)
    assert docs[0].metadata["file"]
    assert fingerprint(files) == fingerprint(files)
    assert fingerprint(files, "model-a") != fingerprint(files, "model-b")


@pytest.mark.llm
def test_run_live():
    assert "Sources" in run(EXAMPLE)
