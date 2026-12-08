"""PDF Question Answering - pypdf pages -> SentenceSplitter -> VectorStoreIndex -> CitationQueryEngine.

Answers carry numbered citations that map back to the PDF file and page. Use ``PDF_QA_FILES`` (comma separated
paths or a folder) to query your own PDFs; otherwise a sample handbook is generated.
"""

from __future__ import annotations

from pathlib import Path

from llama_index.core import Document, Settings, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.query_engine import CitationQueryEngine
from pypdf import PdfReader

from agentkit import env, get_llm_config
from agentkit.adapters import llamaindex as li
from pdf_qa.sample import build_sample

AGENT = "pdf-qa"
EXAMPLE = "What is the refund window and who approves exceptions?"
SAMPLE = Path(__file__).resolve().parents[2] / ".data" / "sample-handbook.pdf"


def pdf_paths() -> list[Path]:
    if spec := env("PDF_QA_FILES"):
        paths: list[Path] = []
        for part in spec.split(","):
            p = Path(part.strip()).expanduser()
            paths += sorted(p.glob("*.pdf")) if p.is_dir() else [p]
        return paths
    return [SAMPLE if SAMPLE.exists() else build_sample(SAMPLE)]


def load_pages(paths: list[Path]) -> list[Document]:
    docs = []
    for path in paths:
        for number, page in enumerate(PdfReader(path).pages, start=1):
            if text := (page.extract_text() or "").strip():
                docs.append(Document(text=text, metadata={"file": path.name, "page": number}))
    return docs


def build() -> CitationQueryEngine:
    cfg = get_llm_config(AGENT, default_tier="fast")
    Settings.embed_model = li.embed_model(cfg)
    nodes = SentenceSplitter(chunk_size=512, chunk_overlap=64).get_nodes_from_documents(load_pages(pdf_paths()))
    index = VectorStoreIndex(nodes)
    return CitationQueryEngine.from_args(index, llm=li.llm(cfg), similarity_top_k=4, citation_chunk_size=512)


def run(prompt: str) -> str:
    response = build().query(prompt)
    refs = [f"[{i}] {n.node.metadata.get('file')} p.{n.node.metadata.get('page')}"
            for i, n in enumerate(response.source_nodes, start=1)]
    return f"{response}\n\n**Citations**\n" + "\n".join(f"- {r}" for r in refs)
