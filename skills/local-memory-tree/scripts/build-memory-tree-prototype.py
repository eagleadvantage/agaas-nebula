#!/usr/bin/env python3
"""Build a deterministic Markdown chunk inventory for local memory-tree review."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

SECRET_RE = re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S+")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")


def chunks_for_file(path: Path, root: Path, max_chars: int):
    text = path.read_text(encoding="utf-8", errors="replace")
    text = SECRET_RE.sub("[REDACTED]", text)
    heading = "root"
    buffer = []
    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            if buffer:
                yield heading, "\n".join(buffer).strip()
                buffer = []
            heading = match.group(2).strip()
        else:
            buffer.append(line)
            if sum(len(x) + 1 for x in buffer) >= max_chars:
                yield heading, "\n".join(buffer).strip()
                buffer = []
    if buffer:
        yield heading, "\n".join(buffer).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_dir")
    parser.add_argument("output_json")
    parser.add_argument("--max-chars", type=int, default=1800)
    args = parser.parse_args()
    root = Path(args.input_dir).resolve()
    if not root.is_dir():
        raise SystemExit(f"input_dir is not a directory: {root}")
    records = []
    for md in sorted(root.rglob("*.md")):
        rel = md.relative_to(root).as_posix()
        for idx, (heading, body) in enumerate(chunks_for_file(md, root, args.max_chars), start=1):
            if not body:
                continue
            digest = hashlib.sha256(f"{rel}:{idx}:{body}".encode()).hexdigest()[:16]
            records.append({"id": digest, "path": rel, "heading": heading, "chunk_index": idx, "chars": len(body), "preview": body[:240]})
    out = {"input_dir": str(root), "chunk_count": len(records), "chunks": records}
    Path(args.output_json).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(args.output_json)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
