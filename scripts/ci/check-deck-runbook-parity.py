#!/usr/bin/env python3
"""Garante que cada célula citada em slides/deck/slides/*.md (campo run:) existe no runbook."""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RUNBOOK = REPO / "runbook-ui" / "runbook.yaml"
SLIDES = REPO / "slides" / "deck" / "slides"


def cell_ids(runbook_text: str) -> set[str]:
    ids: set[str] = set()
    for line in runbook_text.splitlines():
        m = re.match(r"^\s{6}- id: (\S+)", line)
        if m:
            ids.add(m.group(1))
    return ids


def slide_run_refs(slide_path: Path) -> list[str]:
    text = slide_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return []
    end = text.index("\n---", 4)
    front = text[4:end]
    refs: list[str] = []
    for line in front.splitlines():
        if line.strip().startswith("run:"):
            _, _, value = line.partition(":")
            for part in value.replace(";", ",").split(","):
                ref = part.strip()
                if ref:
                    refs.append(ref)
    return refs


def main() -> int:
    if not RUNBOOK.is_file():
        print(f"runbook ausente: {RUNBOOK}", file=sys.stderr)
        return 1
    runbook_text = RUNBOOK.read_text(encoding="utf-8")
    cells = cell_ids(runbook_text)
    if not cells:
        print("nenhuma célula encontrada no runbook", file=sys.stderr)
        return 1

    missing: list[tuple[str, str]] = []
    for md in sorted(SLIDES.glob("*.md")):
        if md.name.startswith("_"):
            continue
        for ref in slide_run_refs(md):
            if ref not in cells:
                missing.append((md.name, ref))

    if missing:
        print("paridade deck ↔ runbook: FALHOU", file=sys.stderr)
        for slide, ref in missing:
            print(f"  {slide}: run '{ref}' não existe em runbook.yaml", file=sys.stderr)
        return 1

    print(f"paridade ok: {len(cells)} células, slides conferidos em {SLIDES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())