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
echo "  export TWINE_USERNAME=__token__"
echo "  export TWINE_PASSWORD=pypi-XXXX   # from https://pypi.org/manage/account/token/"
echo "  twine upload dist/*"
echo ""
echo "Or: twine upload dist/*   (prompts for token)"
