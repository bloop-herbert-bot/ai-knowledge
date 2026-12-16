#!/usr/bin/env python3
"""Check every entry under knowledge/ against the format in AGENTS.md. Exit 1 on any problem.

    pip install pyyaml
    python tools/check_entries.py            # all entries
    python tools/check_entries.py FILE...    # only these, titles are still compared with all entries
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE = ROOT / "knowledge"
PATH = re.compile(r"^knowledge/(dev|user)/[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
TAG = re.compile(r"^[a-z0-9][a-z0-9-]{1,29}$")
URL = re.compile(r"^https://[^\s<>\"']+$")
FENCE = re.compile(r"^\s*(```|~~~)")
KEYS = {"tags", "verified", "applies_to", "proposed_by"}
REQUIRED = {"tags", "verified"}
MAX_BYTES = 25_000
MAX_SLUG = 64
# The same patterns as the proposal check of the RAG server (iobroker_rag/proposals.py).
SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{20,}|sk-ant-[A-Za-z0-9_-]{20,}"
                    r"|sk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|xox[abpr]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY"
                    r"|AIza[0-9A-Za-z_-]{35})")
PRIVATE_NET = re.compile(r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b")
EMAIL = re.compile(r"[\w.+-]+@([\w-]+\.[\w.-]+)")
EXAMPLE_DOMAINS = ("example.com", "example.org", "example.net", "github.com", "mail.com")


def headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """(line number, level, text) of every heading outside code fences."""
    found, fenced = [], False
    for n, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
            continue
        m = None if fenced else re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line)
        if m:
            found.append((n, len(m.group(1)), m.group(2)))
    return found


def check_file(path: Path) -> tuple[list[str], str | None]:
    """(problems, title)"""
    rel = path.relative_to(ROOT).as_posix()
    problems: list[str] = []
    if not PATH.match(rel):
        problems.append("path must be knowledge/dev/<slug>.md or knowledge/user/<slug>.md, slug in lower case with '-'")
    if len(path.stem) > MAX_SLUG:
        problems.append(f"file name longer than {MAX_SLUG} characters")
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES:
        problems.append(f"{len(raw)} bytes, at most {MAX_BYTES}")
    try:
        text = raw.decode("utf-8").replace("\r\n", "\n")   # a Windows checkout may have CRLF
    except UnicodeDecodeError:
        return problems + ["not UTF-8"], None
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not match:
        return problems + ["front matter missing: the file must start with '---', the fields and '---'"], None
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as e:
        return problems + [f"front matter is no valid YAML: {e}"], None
    if not isinstance(meta, dict):
        return problems + ["front matter must be key: value pairs"], None
    if unknown := sorted(set(meta) - KEYS):
        problems.append(f"unknown fields {unknown}, allowed: {sorted(KEYS)}")
    if missing := sorted(REQUIRED - set(meta)):
        problems.append(f"missing fields {missing}")
    tags = meta.get("tags")
    if "tags" in meta and (not isinstance(tags, list) or not 1 <= len(tags) <= 8
                           or not all(isinstance(t, str) and TAG.match(t) for t in tags)):
        problems.append("tags: a list of 1 to 8 tags, lower case letters, digits and '-'")
    verified = meta.get("verified")
    if "verified" in meta:
        if isinstance(verified, str):
            try:
                verified = dt.date.fromisoformat(verified)
            except ValueError:
                verified = None
        if not isinstance(verified, dt.date):
            problems.append("verified: a date YYYY-MM-DD")
        elif verified > dt.date.today() + dt.timedelta(days=1):
            problems.append("verified: date in the future")
    for key, limit in (("applies_to", 80), ("proposed_by", 100)):
        if key in meta and (not isinstance(meta[key], str) or len(meta[key]) > limit):
            problems.append(f"{key}: text of at most {limit} characters")

    body = text[match.end():]
    lines = body.splitlines()
    heads = headings(lines)
    first = next((n for n, line in enumerate(lines) if line.strip()), None)
    h1 = [h for h in heads if h[1] == 1]
    title = h1[0][2] if h1 else None
    if len(h1) != 1 or first is None or h1[0][0] != first:
        problems.append("exactly one '# ' heading, the title, as the first line after the front matter")
    elif not 10 <= len(title) <= 120:
        problems.append(f"title: {len(title)} characters, allowed 10 to 120")
    sources = [h for h in heads if h[1] == 2 and h[2].strip().lower() == "sources"]
    if len(sources) != 1:
        problems.append("exactly one '## Sources' section")
    else:
        start = sources[0][0]
        end = next((h[0] for h in heads if h[0] > start and h[1] <= 2), len(lines))
        links = [line.strip()[2:].split()[0] for line in lines[start + 1:end] if line.strip().startswith("- ")]
        if not 1 <= len(links) <= 10 or not all(URL.match(link) for link in links):
            problems.append("## Sources: 1 to 10 list items, each starting with an https link")
        if first is not None and h1:
            content = "\n".join(lines[h1[0][0] + 1:start]).strip()
            if len(content) < 200:
                problems.append(f"text between title and '## Sources': {len(content)} characters, at least 200")
    if SECRET.search(text):
        problems.append("contains something that looks like a credential (token, key)")
    emails = [d for d in EMAIL.findall(body) if not d.lower().rstrip(".").endswith(EXAMPLE_DOMAINS)]
    if PRIVATE_NET.search(text) or emails:
        problems.append("contains a private IP address or an e-mail address; use placeholders like 192.0.2.10")
    return problems, title


def main(argv: list[str]) -> int:
    every = sorted(p for p in KNOWLEDGE.rglob("*") if p.is_file() and p.name != ".gitkeep")
    wanted = {Path(a).resolve() for a in argv} if argv else None
    titles: dict[str, Path] = {}
    bad = 0
    for path in every:
        problems, title = check_file(path)
        if title:
            key = re.sub(r"\W+", " ", title.lower()).strip()
            if key in titles:
                problems.append(f"same title as {titles[key].relative_to(ROOT).as_posix()}")
            titles.setdefault(key, path)
        if wanted is not None and path.resolve() not in wanted:
            continue
        for p in problems:
            print(f"{path.relative_to(ROOT).as_posix()}: {p}")
        bad += bool(problems)
    checked = len(wanted) if wanted is not None else len(every)
    print(f"{checked} entries checked, {bad} with problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
