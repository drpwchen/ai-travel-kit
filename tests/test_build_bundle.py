"""scripts/build_bundle.py 的檔案清單：只看 git 追蹤的 .md，漏列的追蹤檔仍要抓出來。

執行：python -m pytest tests
"""
import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("build_bundle", ROOT / "scripts" / "build_bundle.py")
bb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bb)


def _write(root: Path, rel: str, text: str = "x\n") -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    for rel in ["START.md", "guide/a.md", "README.md"]:
        _write(tmp_path, rel)
    _git(tmp_path, "add", "--", "START.md", "guide/a.md", "README.md")
    return tmp_path


ORDER = ["START.md", "guide/a.md"]


def test_untracked_md_is_ignored(repo: Path) -> None:
    _write(repo, "NEXT.md")
    _write(repo, "notes/scratch.md")
    assert bb.find_missing(repo, ORDER) == []


def test_tracked_but_unlisted_md_is_reported(repo: Path) -> None:
    _write(repo, "guide/new.md")
    _git(repo, "add", "--", "guide/new.md")
    assert bb.find_missing(repo, ORDER) == ["guide/new.md"]


def test_fallback_without_git_skips_next_and_my(tmp_path: Path) -> None:
    for rel in ["START.md", "guide/a.md", "NEXT.md", "my/my-travel-kit.md", "guide/extra.md"]:
        _write(tmp_path, rel)
    assert bb.find_missing(tmp_path, ORDER) == ["guide/extra.md"]


def test_real_repo_order_is_complete_and_bundle_fresh() -> None:
    assert bb.find_missing() == []
    assert bb.OUT.read_text(encoding="utf-8") == bb.build()
