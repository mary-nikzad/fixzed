#!/usr/bin/env bash
# Push fixzed to https://github.com/mary-nikzad/fixzed
set -euo pipefail
cd "$(dirname "$0")/.."

if ! git remote get-url origin &>/dev/null; then
  git remote add origin https://github.com/mary-nikzad/fixzed.git
fi

echo "==> Ensure the repo exists: https://github.com/new  → name: fixzed, owner: mary-nikzad"
echo "==> Pushing main..."
git push -u origin main
echo "==> Done: https://github.com/mary-nikzad/fixzed"
