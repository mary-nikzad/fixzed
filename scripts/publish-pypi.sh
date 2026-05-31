#!/usr/bin/env bash
# Build and upload fixzed to PyPI (maintainer only).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

pip install -U pip build twine -q
python -m build
echo ""
echo "Built dist/. Upload with:"
echo "  twine upload --repository testpypi dist/*   # optional test"
echo "  twine upload dist/*"
