import pytest
from llama_index.core.schema import QueryBundle, TextNode

from hybrid_search_rag.agent import EXAMPLE, BM25Retriever, run

TEXTS = ["Python was created by Guido van Rossum and is dynamically typed.",
         "Rust is a systems language focused on memory safety.",
         "The Eiffel Tower is in Paris."]


def test_bm25_ranks_keyword_match_first():
    nodes = [TextNode(text=t) for t in TEXTS]
    hits = BM25Retriever(nodes, top_k=2).retrieve(QueryBundle("Guido van Rossum typing"))
    assert hits[0].node.get_content() == TEXTS[0]
    assert len(hits) == 2


@pytest.mark.llm
def test_run_live():
    assert "wikipedia.org" in run(EXAMPLE)
