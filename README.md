# fixzed

[![GitHub](https://img.shields.io/github/stars/mary-nikzad/fixzed?style=social)](https://github.com/mary-nikzad/fixzed)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Ollama](https://img.shields.io/badge/Ollama-local-green.svg)](https://ollama.com)

**Local-first AI code reviewer** — detailed reviews on your machine. No API keys, no cloud, no code leaving your box. Powered by [Ollama](https://ollama.com).

<p align="center">
<pre>
 ███████╗██╗██╗  ██╗███████╗███████╗██████╗
 ██╔════╝██║╚██╗██╔╝╚══███╔╝██╔════╝██╔══██╗
 █████╗  ██║ ╚███╔╝   ███╔╝ █████╗  ██║  ██║
 ██╔══╝  ██║ ██╔██╗  ███╔╝  ██╔══╝  ██║  ██║
 ██║     ██║██╔╝ ██╗███████╗███████╗██████╔╝
 ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═════╝
</pre>
</p>

## Features

- **100% local** — uses Ollama on your machine
- **Deep reviews** — security, bugs, performance, maintainability, per-file scores
- **Built for real repos** — git diff mode, `.gitignore` aware, parallel reviews, caching
- **Simple CLI** — `review`, `report`, `fix`, markdown/JSON output

## Requirements

- [Python](https://www.python.org/downloads/) 3.10+
- [Ollama](https://ollama.com) running locally
- At least one coder model (e.g. `qwen2.5-coder:7b`)

## Install

### Recommended: pip

```bash
pip install fixzed
```

### From source (GitHub)

```bash
git clone https://github.com/mary-nikzad/fixzed.git
cd fixzed
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

### One-line installer (macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/mary-nikzad/fixzed/main/scripts/install.sh | bash
```

Adds `fixzed` to `~/.local/bin` (ensure that directory is on your `PATH`).

### Optional: npx

For teams that prefer npm (still requires Python + Ollama):

```bash
npx fixzed commands
```

## Quick start

```bash
# 1. Ollama
ollama serve
ollama pull qwen2.5-coder:7b

# 2. fixzed
fixzed init
fixzed status
fixzed review .
fixzed report . -o review.md
```

List every command:

```bash
fixzed commands
```

## Commands

| Command | Description |
|---------|-------------|
| `fixzed commands` | Full command reference |
| `fixzed init` | Create `~/.config/fixzed/config.yaml` |
| `fixzed status` | Check Ollama and model |
| `fixzed models` | List installed models |
| `fixzed review [PATH]` | Run a code review |
| `fixzed report [PATH] -o out.md` | Review and save report |
| `fixzed fix FILE` | Suggest a bug-fix patch |

### Useful flags

```bash
fixzed review --changed              # only git-changed files
fixzed review --changed --base main  # diff against main
fixzed review . --depth quick        # faster, fewer findings
fixzed report . --format json -o report.json
export FIXZED_NO_SPLASH=1            # snappier terminal
```

## Configuration

`~/.config/fixzed/config.yaml` (created by `fixzed init`):

```yaml
ollama_host: http://127.0.0.1:11434
model: qwen2.5-coder:7b
review_depth: deep   # quick | standard | deep
max_workers: 4
```

Environment variables: `FIXZED_MODEL`, `FIXZED_OLLAMA_HOST`, `FIXZED_NO_SPLASH`.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
