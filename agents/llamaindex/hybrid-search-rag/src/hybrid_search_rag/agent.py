"""Hybrid Search RAG - BM25 (bm25s) + vector retrieval fused with reciprocal rank fusion over live Wikipedia pages.

Flow: search Wikipedia for the question -> fetch the top pages -> chunk -> two retrievers -> QueryFusionRetriever
(reciprocal_rerank) -> answer with the fused context and cite the pages.
"""

from __future__ import annotations

import logging

import bm25s
from llama_index.core import Document, Settings, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.retrievers import BaseRetriever, QueryFusionRetriever
from llama_index.core.schema import NodeWithScore, QueryBundle, TextNode

from agentkit import get_llm_config
from agentkit.adapters import llamaindex as li
from agentkit.tools import ToolError, get_wikipedia_page, search_wikipedia

AGENT = "hybrid-search-rag"
EXAMPLE = "Which programming language was created by Guido van Rossum and what is its typing discipline?"
TOP_K = 5
logging.getLogger("bm25s").setLevel(logging.WARNING)


class BM25Retriever(BaseRetriever):
    """Keyword retriever backed by the ``bm25s`` library (fast, pure-Python BM25)."""

    def __init__(self, nodes: list[TextNode], top_k: int = TOP_K) -> None:
        super().__init__()
        self._nodes = nodes
        self._top_k = min(top_k, len(nodes))
        self._index = bm25s.BM25()
        self._index.index(bm25s.tokenize([n.get_content() for n in nodes], stopwords="en", show_progress=False),
                          show_progress=False)

    def _retrieve(self, query_bundle: QueryBundle) -> list[NodeWithScore]:
        tokens = bm25s.tokenize([query_bundle.query_str], stopwords="en", show_progress=False)
        ids, scores = self._index.retrieve(tokens, k=self._top_k, show_progress=False)
        return [NodeWithScore(node=self._nodes[i], score=float(s)) for i, s in zip(ids[0], scores[0], strict=True)]


def fetch_corpus(question: str, pages: int = 4) -> list[Document]:
    docs = []
    for hit in search_wikipedia(question, limit=pages):
        try:
            page = get_wikipedia_page(hit["title"], max_chars=12000)
        except ToolError:
            continue
        docs.append(Document(text=page["content"], metadata={"title": page["title"], "url": page["url"]}))
    if not docs:
        raise ToolError(f"No Wikipedia pages found for {question!r}")
    return docs


def build(question: str = EXAMPLE) -> RetrieverQueryEngine:
    cfg = get_llm_config(AGENT, default_tier="fast")
    Settings.embed_model = li.embed_model(cfg)
    llm = li.llm(cfg)
    nodes = SentenceSplitter(chunk_size=400, chunk_overlap=40).get_nodes_from_documents(fetch_corpus(question))
    vector = VectorStoreIndex(nodes).as_retriever(similarity_top_k=TOP_K)
    fused = QueryFusionRetriever([BM25Retriever(nodes), vector], llm=llm, mode="reciprocal_rerank",
                                 similarity_top_k=TOP_K, num_queries=1, use_async=False)
    return RetrieverQueryEngine.from_args(fused, llm=llm)


def run(prompt: str) -> str:
    response = build(prompt).query(prompt)
    sources = {n.node.metadata["url"]: n.node.metadata["title"] for n in response.source_nodes}
    return f"{response}\n\n**Sources (BM25 + vector, RRF)**\n" + "\n".join(
        f"- [{title}]({url})" for url, title in sources.items())
