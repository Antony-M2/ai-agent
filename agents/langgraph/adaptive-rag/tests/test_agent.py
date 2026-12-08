import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding

from adaptive_rag.agent import EXAMPLE, DiskCachedEmbeddings, build, chunk_markdown, corpus_paths, run


def test_build(dummy_key):
    assert build() is not None


def test_corpus_and_chunking():
    assert corpus_paths()
    chunks = chunk_markdown("# Title\nintro\n## Part\n" + "x" * 4000, "doc.md", max_chars=1800)
    assert chunks[0].metadata == {"source": "doc.md", "section": "Title"}
    assert {c.metadata["section"] for c in chunks[1:]} == {"Part"}
    assert all(len(c.page_content) <= 1800 for c in chunks)


def test_embedding_cache_is_per_model(tmp_path):
    class Counting(DeterministicFakeEmbedding):
        model: str = "fake"                      # real Gemini/OpenAI embeddings expose .model too
        calls: int = 0

        def embed_documents(self, texts):
            self.calls += len(texts)
            return super().embed_documents(texts)

    path = tmp_path / "embeddings.json"
    first = Counting(size=8, model="model-a")
    cached = DiskCachedEmbeddings(first, path)
    vectors = cached.embed_documents(["alpha", "beta"])
    assert DiskCachedEmbeddings(first, path).embed_documents(["alpha", "beta"]) == vectors
    assert first.calls == 2                      # second pass came from disk

    other = Counting(size=8, model="model-b")
    DiskCachedEmbeddings(other, path).embed_documents(["alpha"])
    assert other.calls == 1                      # a different model is not served model-a vectors


def test_embedding_cache_keeps_finished_batches(tmp_path):
    class FailsSecondBatch(DeterministicFakeEmbedding):
        model: str = "fake"
        batches: int = 0

        def embed_documents(self, texts):
            self.batches += 1
            if self.batches == 2:
                raise RuntimeError("429 daily quota")
            return super().embed_documents(texts)

    path = tmp_path / "embeddings.json"
    texts = [f"chunk {i}" for i in range(60)]  # two batches of up to 50
    with pytest.raises(RuntimeError):
        DiskCachedEmbeddings(FailsSecondBatch(size=8), path).embed_documents(texts)
    assert len(DiskCachedEmbeddings(FailsSecondBatch(size=8), path).cache) == 50


@pytest.mark.llm
def test_run_live():
    assert str(run(EXAMPLE)).strip()
