# fixzed (npm)

Thin **npx** launcher for the [fixzed](https://pypi.org/project/fixzed) Python CLI.

## Requirements

- **Node.js** 18+ (for `npx` only)
- **Python** 3.10+
- **Ollama** + a coder model for actual reviews

## Use without installing globally

```bash
npx fixzed init
npx fixzed status
npx fixzed review .
npx fixzed report . -o review.md
```

First run installs the Python package via `pip install fixzed`.

## Install globally

```bash
npm install -g fixzed
fixzed review --changed
```

## Dev (this monorepo)

```bash
export FIXZED_DEV=1
npx fixzed review .
```

Uses `../src/fixzed` instead of PyPI.

## Publish to npm

1. Publish Python to PyPI first (`pip install fixzed` must work).
2. Update `repository` URLs in `package.json`.
3. From this folder:

```bash
npm login
npm publish --access public
```

Package name `fixzed` must be available on npm registry.
