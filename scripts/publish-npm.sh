#!/usr/bin/env bash
# Publish npm wrapper (requires: npm login, PyPI package or git URL in npm/bin/fixzed.js)
set -euo pipefail
cd "$(dirname "$0")/../npm"
echo "Publishing fixzed@$(node -p "require('./package.json').version") to npm..."
npm publish --access public
