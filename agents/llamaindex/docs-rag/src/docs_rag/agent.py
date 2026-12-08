"""Docs RAG Q&A - indexes the repository's markdown docs into a persistent VectorStoreIndex and answers with sources.

The index is persisted under ``.data/index`` and rebuilt only when the docs change (content hash manifest).
Point it elsewhere with ``DOCS_RAG_DIR``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from llama_index.core import Document, Settings, StorageContext, VectorStoreIndex, load_index_from_storage
from llama_index.core.node_parser import MarkdownNodeParser

from agentkit import env, get_llm_config
from agentkit.adapters import llamaindex as li

AGENT = "docs-rag"
EXAMPLE = "What frameworks are used in this repository and how many agents use each?"
HERE = Path(__file__).resolve().parents[2]
REPO = HERE.parents[2]
PERSIST = HERE / ".data" / "index"


def corpus_files() -> list[Path]:
    if custom := env("DOCS_RAG_DIR"):
        return sorted(Path(custom).expanduser().rglob("*.md"))
    files = [*sorted((REPO / "docs").rglob("*.md")), REPO / "README.md"]
    return [f for f in files if f.is_file()]


def load_documents(files: list[Path]) -> list[Document]:
    root = REPO if not env("DOCS_RAG_DIR") else Path(env("DOCS_RAG_DIR")).expanduser()
    return [Document(text=f.read_text(encoding="utf-8"), metadata={"file": str(f.relative_to(root))},
                     excluded_embed_metadata_keys=[], excluded_llm_metadata_keys=[]) for f in files]


def fingerprint(files: list[Path], embed_id: str = "") -> str:
    """Hash of the corpus and the embedding model: a change to either rebuilds the index."""
    digest = hashlib.sha256(embed_id.encode())
    for f in files:
        digest.update(str(f).encode() + f.read_bytes())
    return digest.hexdigest()


def get_index() -> VectorStoreIndex:
    cfg = get_llm_config(AGENT, default_tier="fast")
    Settings.embed_model = embed = li.embed_model(cfg)
    files = corpus_files()
    if not files:
        raise FileNotFoundError("No markdown files found to index (set DOCS_RAG_DIR).")
    manifest = PERSIST / "manifest.json"
    stamp = fingerprint(files, f"{type(embed).__name__}:{embed.model_name}")
    if manifest.exists() and json.loads(manifest.read_text()).get("fingerprint") == stamp:
        return load_index_from_storage(StorageContext.from_defaults(persist_dir=str(PERSIST)))
    nodes = MarkdownNodeParser().get_nodes_from_documents(load_documents(files))
    index = VectorStoreIndex(nodes, show_progress=False)
    index.storage_context.persist(persist_dir=str(PERSIST))
    manifest.write_text(json.dumps({"fingerprint": stamp, "files": len(files), "nodes": len(nodes)}))
    return index


def build():
    cfg = get_llm_config(AGENT, default_tier="fast")
    return get_index().as_query_engine(llm=li.llm(cfg), similarity_top_k=6)


def run(prompt: str) -> str:
    response = build().query(prompt)
    sources = sorted({n.node.metadata.get("file", "?") for n in response.source_nodes})
    return f"{response}\n\n**Sources:** " + ", ".join(f"`{s}`" for s in sources)
