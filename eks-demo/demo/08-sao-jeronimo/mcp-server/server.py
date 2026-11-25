#!/usr/bin/env python3
"""Lean runbook MCP server (lexical BM25-ish scoring, no embeddings).

Swap later for pgvector/Qdrant; the tool name search_runbooks stays stable.
"""
from __future__ import annotations

import math
import os
import re
from collections import Counter
from pathlib import Path

from mcp.server.fastmcp import FastMCP

CORPUS_DIR = Path(os.environ.get("RUNBOOK_CORPUS", "/corpus"))

mcp = FastMCP("sao-jeronimo-runbooks")


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _load_docs() -> list[dict[str, str]]:
    docs: list[dict[str, str]] = []
    if not CORPUS_DIR.exists():
        return docs
    for path in sorted(CORPUS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        docs.append({"id": path.stem, "path": path.name, "text": text})
    return docs


def _score(query: str, text: str) -> float:
    q = _tokenize(query)
    t = _tokenize(text)
    if not q or not t:
        return 0.0
    tf = Counter(t)
    dl = len(t)
    avgdl = max(dl, 1)
    # Tiny BM25 with k1=1.2, b=0.75; df assumed 1 (single-corpus demo).
    score = 0.0
    for term in q:
        f = tf.get(term, 0)
        if f == 0:
            continue
        idf = math.log(1 + 1.0)
        score += idf * (f * 2.2) / (f + 1.2 * (1 - 0.75 + 0.75 * dl / avgdl))
    return score


@mcp.tool()
def search_runbooks(query: str, limit: int = 3) -> str:
    """Search SRE Day runbooks (crashloop, OOM, config, latency, missing secret)."""
    docs = _load_docs()
    if not docs:
        return "corpus vazio: nenhum runbook montado em /corpus"
    ranked = sorted(docs, key=lambda d: _score(query, d["text"]), reverse=True)
    top = [d for d in ranked if _score(query, d["text"]) > 0][: max(1, min(limit, 5))]
    if not top:
        top = ranked[:1]
    parts = [f"# {d['path']}\n{d['text'].strip()}" for d in top]
    return "\n\n---\n\n".join(parts)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
