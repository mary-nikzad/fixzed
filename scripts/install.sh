#!/usr/bin/env bash
# fixzed installer — local Python venv (no cloud)
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/mary-nikzad/fixzed/main/scripts/install.sh | bash
#   ./scripts/install.sh
set -euo pipefail

REPO_URL="${FIXZED_REPO:-https://github.com/mary-nikzad/fixzed.git}"
INSTALL_DIR="${FIXZED_INSTALL_DIR:-$HOME/.local/share/fixzed}"
BIN_DIR="${FIXZED_BIN_DIR:-$HOME/.local/bin}"

echo "==> fixzed installer"

if ! command -v python3 >/dev/null 2>&1; then
  echo "error: python3 is required (3.10+)" >&2
  exit 1
fi

python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || {
  echo "error: Python 3.10+ required" >&2
  exit 1
}

mkdir -p "$INSTALL_DIR" "$BIN_DIR"

# Install from git clone or current directory
if [[ -f "${BASH_SOURCE[0]:-}" ]] && [[ -f "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/pyproject.toml" ]]; then
  SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  echo "==> Installing from $SRC"
  python3 -m venv "$INSTALL_DIR/venv"
  # shellcheck disable=SC1091
  source "$INSTALL_DIR/venv/bin/activate"
  pip install -U pip -q
  pip install -e "$SRC" -q
else
  echo "==> Cloning $REPO_URL"
  if [[ ! -d "$INSTALL_DIR/repo/.git" ]]; then
    git clone --depth 1 "$REPO_URL" "$INSTALL_DIR/repo"
  else
    git -C "$INSTALL_DIR/repo" pull --ff-only
  fi
  python3 -m venv "$INSTALL_DIR/venv"
  # shellcheck disable=SC1091
  source "$INSTALL_DIR/venv/bin/activate"
  pip install -U pip -q
  pip install -e "$INSTALL_DIR/repo" -q
fi

WRAPPER="$BIN_DIR/fixzed"
cat > "$WRAPPER" <<EOF
#!/usr/bin/env bash
export FIXZED_NO_SPLASH="\${FIXZED_NO_SPLASH:-}"
exec "$INSTALL_DIR/venv/bin/fixzed" "\$@"
EOF
chmod +x "$WRAPPER"

echo ""
echo "Installed: $WRAPPER"
echo ""
echo "Add to PATH (if needed):"
echo "  export PATH=\"$BIN_DIR:\$PATH\""
echo ""
echo "Next:"
echo "  fixzed commands"
echo "  ollama serve && ollama pull qwen2.5-coder:7b"
echo "  fixzed init && fixzed status && fixzed review ."
echo ""
