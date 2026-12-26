"""The preparation helper must not write Git refs or implicitly publish a package."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = '[project]\nname = "sample"\nversion = "0.1.3"\n\n[tool.sample]\nversion = "0.1.3"\n'


def prepare(folder: Path, request: str, *, branch="release-candidate", dirty=False):
    shutil.copy(ROOT / "release.sh", folder)
    config = folder / "pyproject.toml"
    config.write_text(ORIGINAL)
    # This is an isolated folder. Only branch and cleanliness queries are allowed.
    git = folder / "git"
    git.write_text(
        """#!/bin/sh
case "$1" in
  symbolic-ref) [ -n "$TEST_BRANCH" ] || exit 1
                echo "$TEST_BRANCH" ;;
  status) echo "$TEST_STATUS" ;;
  *) echo "$1" > unexpected-git-operation; exit 2 ;;
esac
"""
    )
    git.chmod(0o755)
    result = subprocess.run(
        ["bash", "release.sh"],
        cwd=folder,
        env={
            "PATH": os.pathsep.join(
                (str(folder), str(Path(sys.executable).parent), os.environ["PATH"])
            ),
            "TEST_BRANCH": branch,
            "TEST_STATUS": " M README.md" if dirty else "",
            "PYTHONDONTWRITEBYTECODE": "1",
        },
        input=request + "\n",
        text=True,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert not (folder / "unexpected-git-operation").exists()
    return result, config.read_text()


def test_prepares_one_project_field_without_a_git_write(tmp_path):
    result, updated = prepare(tmp_path, "0.2.0")
    assert result.returncode == 0, result.stderr
    assert updated == ORIGINAL.replace('"0.1.3"', '"0.2.0"', 1)


@pytest.mark.parametrize("value", ["", "0.1.3", "0.1.2", "0.2/0", "v0.2.0"])
def test_rejects_ambiguous_or_reused_versions(tmp_path, value):
    result, updated = prepare(tmp_path, value)
    assert result.returncode != 0
    assert updated == ORIGINAL


@pytest.mark.parametrize(
    "branch,dirty", [("main", False), ("", False), ("candidate", True)]
)
def test_requires_a_clean_branch_for_the_version_pr(tmp_path, branch, dirty):
    result, updated = prepare(tmp_path, "0.2.0", branch=branch, dirty=dirty)
    assert result.returncode != 0
    assert updated == ORIGINAL
