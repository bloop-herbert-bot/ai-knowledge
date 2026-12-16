"""Tests of the format check: python -m pytest tools"""
import shutil
from pathlib import Path

import pytest

import check_entries as ce

TEMPLATE = (Path(__file__).resolve().parent.parent / "templates" / "entry.md").read_text(encoding="utf-8")
GOOD = TEMPLATE.replace("# A statement or a question as the title", "# jsonConfig labels are translation keys")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for sub in ("dev", "user"):
        (tmp_path / "knowledge" / sub).mkdir(parents=True)
    monkeypatch.setattr(ce, "ROOT", tmp_path)
    monkeypatch.setattr(ce, "KNOWLEDGE", tmp_path / "knowledge")
    return tmp_path


def write(repo: Path, rel: str, text: str) -> Path:
    path = repo / rel
    path.write_text(text, encoding="utf-8")
    return path


def test_template_passes(repo):
    problems, title = ce.check_file(write(repo, "knowledge/dev/jsonconfig-labels.md", GOOD))
    assert problems == [] and title == "jsonConfig labels are translation keys"


def test_comment_in_code_block_is_no_heading(repo):
    text = GOOD.replace("// a short example, only if it helps", "# a shell comment")
    assert ce.check_file(write(repo, "knowledge/dev/x-entry.md", text))[0] == []


@pytest.mark.parametrize("rel, change, word", [
    ("knowledge/misc/x.md", None, "path"),
    ("knowledge/dev/Upper_Case.md", None, "path"),
    ("knowledge/dev/x.md", ("tags: [tag-one, tag-two]", "tags: [Tag One]"), "tags"),
    ("knowledge/dev/x.md", ("verified: 2026-12-16", "verified: 2999-01-01"), "future"),
    ("knowledge/dev/x.md", ("verified: 2026-12-16", "verified: soon"), "verified"),
    ("knowledge/dev/x.md", ("verified: 2026-12-16\n", ""), "missing"),
    ("knowledge/dev/x.md", ("proposed_by:", "author:"), "unknown"),
    ("knowledge/dev/x.md", ("## Example", "# Example"), "exactly one '# '"),
    ("knowledge/dev/x.md", ("- https://github.com", "- http://github.com"), "Sources"),
    ("knowledge/dev/x.md", ("## Sources", "## Links"), "Sources"),
    ("knowledge/dev/x.md", ("// a short example", "// token ghp_" + "a" * 36), "credential"),
    ("knowledge/dev/x.md", ("// a short example", "// host 192.168.0.4"), "private IP"),
])
def test_problems(repo, rel, change, word):
    text = GOOD.replace(*change) if change else GOOD
    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
    problems, _ = ce.check_file(write(repo, rel, text))
    assert any(word in p for p in problems), problems


def test_short_text_and_missing_front_matter(repo):
    short = GOOD.split("# jsonConfig")[0] + "# jsonConfig labels are translation keys\n\nToo short.\n\n## Sources\n\n- https://x.org\n"
    assert any("at least 200" in p for p in ce.check_file(write(repo, "knowledge/dev/a.md", short))[0])
    assert "front matter" in ce.check_file(write(repo, "knowledge/dev/b.md", "# Title only"))[0][0]


def test_main_finds_duplicate_titles(repo, capsys):
    write(repo, "knowledge/dev/one.md", GOOD)
    write(repo, "knowledge/user/two.md", GOOD.replace("translation keys", "translation keys!"))
    assert ce.main([]) == 1 and "same title" in capsys.readouterr().out
    shutil.rmtree(repo / "knowledge" / "user")
    assert ce.main([]) == 0
