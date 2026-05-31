import sys

# Fast path — avoid loading Typer/Rich/httpx for version checks (npx, scripts).
if len(sys.argv) >= 2 and sys.argv[1] in ("-v", "--version"):
    from fixzed import __version__

    print(f"fixzed {__version__}")
    raise SystemExit(0)

if len(sys.argv) >= 2 and sys.argv[1] in ("commands", "cmds", "help"):
    from fixzed.help_text import COMMANDS_BRIEF

    print(COMMANDS_BRIEF)
    raise SystemExit(0)

from fixzed.cli import run

if __name__ == "__main__":
    run()
