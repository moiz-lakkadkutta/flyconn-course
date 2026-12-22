#!/usr/bin/env bash
# Local gate: the same steps as .github/workflows/ci.yml, on the current Python.
# Run it before merging while GitHub Actions only runs on manual dispatch.
set -euo pipefail
cd "$(dirname "$0")/.."

uv sync --locked
uv run ruff check .
uv run ruff format --check .
# notebooks and their .py pairs are in sync (works on an uncommitted tree too)
before=$(cat notebooks/0*.py notebooks/0*.ipynb | shasum)
uv run jupytext --sync -q notebooks/0*.py
[ "$before" = "$(cat notebooks/0*.py notebooks/0*.ipynb | shasum)" ] || {
  echo "jupytext --sync changed notebooks/: commit the synced pair" >&2
  exit 1
}
uv run pytest
uv run pytest --nbmake --nbmake-timeout=600 notebooks/
scripts/build_site.sh --strict
echo "check.sh: all steps passed"
