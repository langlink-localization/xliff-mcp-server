#!/usr/bin/env bash
# Prepare the version-only change for review. Publishing is handled by the tag workflow.
set -euo pipefail
cd -- "$(dirname -- "$0")"

branch=$(git symbolic-ref --quiet --short HEAD) || {
    echo '请先切换到准备版本变更的分支。' >&2
    exit 1
}
changes=$(git status --porcelain)
if [[ -z "$branch" || "$branch" == main || -n "$changes" ]]; then
    echo '请在干净的版本变更分支上准备 PR。' >&2
    exit 1
fi

read -r -p '输入新版本号（不含 v 前缀） ' new_version
python - "$new_version" <<'PY'
import re
import sys
from pathlib import Path

from packaging.version import InvalidVersion, Version

config = Path("pyproject.toml")
text = config.read_bytes().decode("utf-8")
project = re.search(r"(?ms)^\[project\][ \t]*\r?\n(.*?)(?=^\[|\Z)", text)
if not project:
    raise SystemExit("缺少 [project]。")
versions = list(re.finditer(r'(?m)^version = "([^"]+)"\r?$', project[1]))
if len(versions) != 1:
    raise SystemExit("找不到唯一的项目版本。")
current = versions[0]
requested = sys.argv[1]
try:
    value = Version(requested)
except InvalidVersion:
    raise SystemExit("请输入有效的版本号。") from None
if str(value) != requested or value <= Version(current[1]):
    raise SystemExit("请使用规范格式并递增版本号。")

start, end = (project.start(1) + i for i in current.span(1))
config.write_bytes((text[:start] + requested + text[end:]).encode("utf-8"))
print(f"已准备 {current[1]} → {requested}。请检查差异，通过 PR 合入后另行确认发布。")
PY
