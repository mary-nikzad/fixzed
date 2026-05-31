# Contributing to fixzed

Thanks for helping make fixzed better.

## Development setup

```bash
git clone https://github.com/mary-nikzad/fixzed.git
cd fixzed
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

You need [Ollama](https://ollama.com) and a model for manual CLI testing:

```bash
ollama pull qwen2.5-coder:7b
fixzed status
```

## Run tests

```bash
pytest
ruff check src tests
```

## Pull requests

1. Fork the repo and create a branch from `main`
2. Keep changes focused; match existing code style
3. Add or update tests when behavior changes
4. Ensure `pytest` passes
5. Open a PR with a clear description and how you tested it

## Reporting bugs

Open a [GitHub issue](https://github.com/mary-nikzad/fixzed/issues) with:

- OS and Python version
- `fixzed --version` and `fixzed status` output
- Steps to reproduce
- Expected vs actual behavior

## Feature ideas

Open an issue first for larger changes so we can align on design before you invest a big PR.
