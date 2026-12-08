"""Adaptive RAG over the repository documentation.

Graph::

    START -> retrieve -> grade --(nothing relevant & rewrites < 2)--> rewrite -> retrieve
                              \\--(relevant docs)--> generate -> END

Chunks are embedded once (Gemini or OpenAI embeddings) and cached in ``.data/embeddings.json``.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Literal, TypedDict

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.vectorstores import InMemoryVectorStore
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from agentkit import env, get_llm_config
from agentkit.adapters import langchain as lc

AGENT = "adaptive-rag"
EXAMPLE = "How do I switch every agent to Groq but keep one agent on Gemini?"
REPO = Path(__file__).resolve().parents[5]
DATA = Path(__file__).resolve().parents[2] / ".data"
MAX_REWRITES = 2


def corpus_paths() -> list[Path]:
    root = Path(env("ADAPTIVE_RAG_DOCS", str(REPO / "docs")))
    paths = sorted(root.rglob("*.md")) if root.exists() else []
    readme = REPO / "README.md"
    return paths + ([readme] if readme.exists() else [])


def chunk_markdown(text: str, source: str, max_chars: int = 1800) -> list[Document]:
    """Split by markdown headings, then by size; keep the heading path as metadata."""
    docs, heading = [], ""
    for block in re.split(r"(?m)^(?=#{1,3} )", text):
        if not block.strip():
            continue
        first = block.splitlines()[0]
        heading = first.lstrip("# ").strip() if first.startswith("#") else heading
        for i in range(0, len(block), max_chars):
            docs.append(Document(page_content=block[i:i + max_chars], metadata={"source": source, "section": heading}))
    return docs


class DiskCachedEmbeddings(Embeddings):
    """Wraps an embedding model and caches document vectors on disk, keyed by model and content hash."""

    def __init__(self, inner: Embeddings, path: Path) -> None:
        self.inner, self.path = inner, path
        model = getattr(getattr(inner, "inner", inner), "model", type(inner).__name__)
        self.prefix = f"{model}:"
        self.cache: dict[str, list[float]] = json.loads(path.read_text()) if path.exists() else {}

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        keys = [self.prefix + hashlib.sha256(t.encode()).hexdigest() for t in texts]
        missing = [i for i, k in enumerate(keys) if k not in self.cache]
        for start in range(0, len(missing), 50):
            batch = missing[start:start + 50]
            vectors = self.inner.embed_documents([texts[i] for i in batch])
            self.cache.update({keys[i]: v for i, v in zip(batch, vectors, strict=True)})
            self._save()  # after every batch, so a run stopped by a daily quota keeps its progress
        return [self.cache[k] for k in keys]

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.cache))
        tmp.replace(self.path)

    def embed_query(self, text: str) -> list[float]:
        return self.inner.embed_query(text)


def build_store() -> InMemoryVectorStore:
    docs = [d for p in corpus_paths() for d in chunk_markdown(p.read_text(encoding="utf-8"), str(p.relative_to(REPO)))]
    if not docs:
        raise RuntimeError("No markdown documents found to index (set ADAPTIVE_RAG_DOCS).")
    embedder = DiskCachedEmbeddings(lc.embeddings(get_llm_config(AGENT)), DATA / "embeddings.json")
    return InMemoryVectorStore.from_documents(docs, embedder)


class Grade(BaseModel):
    relevant: bool = Field(description="Does the chunk help answer the question?")


class State(TypedDict, total=False):
    question: str
    query: str
    docs: list[Document]
    rewrites: int
    answer: str


def make_graph(store: InMemoryVectorStore) -> Any:
    cfg = get_llm_config(AGENT, default_tier="fast")

    def retrieve(state: State) -> State:
        query = state.get("query") or state["question"]
        return {"docs": store.similarity_search(query, k=6), "query": query}

    def grade(state: State) -> State:
        grader = lc.structured_model(get_llm_config(AGENT, default_tier="lite"), Grade)
        kept = []
        for doc in state["docs"]:
            verdict = grader.invoke([SystemMessage("Grade retrieval relevance strictly."),
                                     HumanMessage(f"Question: {state['question']}\n\nChunk:\n{doc.page_content}")])
            if verdict.relevant:
                kept.append(doc)
        return {"docs": kept}

    def decide(state: State) -> Literal["rewrite", "generate"]:
        return "rewrite" if not state["docs"] and state.get("rewrites", 0) < MAX_REWRITES else "generate"

    def rewrite(state: State) -> State:
        better = lc.chat_model_resilient(cfg).invoke([
            SystemMessage("Rewrite the question into a better search query for technical documentation. "
                          "Return only the query."), HumanMessage(state["question"])])
        return {"query": lc.text(better).strip(), "rewrites": state.get("rewrites", 0) + 1}

    def generate(state: State) -> State:
        if not state["docs"]:
            return {"answer": "I could not find this in the documentation."}
        context = "\n\n".join(f"[{i + 1}] ({d.metadata['source']} > {d.metadata['section']})\n{d.page_content}"
                              for i, d in enumerate(state["docs"]))
        reply = lc.chat_model_resilient(cfg).invoke([
            SystemMessage("Answer only from the context. Cite chunks like [1]. Include commands verbatim."),
            HumanMessage(f"Context:\n{context}\n\nQuestion: {state['question']}")])
        sources = sorted({f"{d.metadata['source']} > {d.metadata['section']}" for d in state["docs"]})
        return {"answer": lc.text(reply) + "\n\n**Sources:** " + "; ".join(sources)}

    graph = StateGraph(State)
    for name, fn in [("retrieve", retrieve), ("grade", grade), ("rewrite", rewrite), ("generate", generate)]:
        graph.add_node(name, fn)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges("grade", decide)
    graph.add_edge("rewrite", "retrieve")
    graph.add_edge("generate", END)
    return graph.compile(name=AGENT)


def build() -> Any:
    return make_graph(InMemoryVectorStore(lc.embeddings(get_llm_config(AGENT))))


def run(prompt: str) -> str:
    return make_graph(build_store()).invoke({"question": prompt, "rewrites": 0})["answer"]
