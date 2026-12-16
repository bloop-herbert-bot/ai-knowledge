#!/usr/bin/env python3
"""List existing documentation and entries on the subject of the given entries, from the public RAG server.
Information for the reviewer, never a failure: an unreachable server only prints a note.

    python tools/similar.py knowledge/dev/x.md [...]       # markdown to stdout
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

RAG = os.environ.get("RAG_URL", "https://rag.iobroker.net")


def question_of(path: Path) -> str:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = text.split("\n## Sources", 1)[0]
    return " ".join(text.replace("#", " ").split())[:1500]


def search(question: str) -> list[dict]:
    body = json.dumps({"question": question, "top_k": 5}).encode()
    request = urllib.request.Request(f"{RAG}/query", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)["sources"]


def link(source: dict) -> str:
    name = source["repo"].split("/")[1]
    path = source["file"][len(name) + 1:] if source["file"].startswith(f"{name}/") else source["file"]
    return f"https://github.com/{source['repo']}/blob/HEAD/{path}"


def main(paths: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    print("### Existing documentation and entries on the same subject\n")
    for name in paths:
        path = Path(name)
        if not path.exists() or path.suffix != ".md":
            continue
        print(f"**{name}**\n")
        try:
            sources = search(question_of(path))
        except Exception as e:      # information only
            print(f"- search failed: {e}\n")
            continue
        for s in sources:
            section = f" § {s['section']}" if s.get("section") else ""
            mark = " (community)" if s.get("community") else ""
            print(f"- [{s['file']}{section}]({link(s)}){mark}, relevance {s['relevance']}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
