"""Plain-text command reference (fast to print, no Rich markup)."""

COMMANDS_BRIEF = """
fixzed — local AI code review (Ollama, no cloud)

COMMANDS
  fixzed commands          List all commands (this help)
  fixzed init              Create ~/.config/fixzed/config.yaml
  fixzed status            Check Ollama connection and model
  fixzed models            List installed Ollama models
  fixzed review [PATH]     Run a detailed code review
  fixzed report [PATH]     Review and save Markdown/JSON report
  fixzed fix FILE          Suggest a minimal bug-fix patch

COMMON FLAGS
  --changed, -c            Only git-changed files
  --base REF               Git diff base (default: HEAD)
  --depth quick|standard|deep
  --model, -m MODEL        Ollama model override
  --quiet, -q              Skip splash (faster)
  --no-cache               Ignore cached file reviews
  -v, --version            Print version

EXAMPLES
  fixzed init
  fixzed status
  fixzed review .
  fixzed review --changed
  fixzed report src/ -o review.md
  fixzed fix api.py -i "null pointer"

INSTALL
  pip install fixzed
  git clone https://github.com/mary-nikzad/fixzed
  curl -fsSL https://raw.githubusercontent.com/mary-nikzad/fixzed/main/scripts/install.sh | bash
""".strip()
