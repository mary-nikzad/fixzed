# Changelog

All notable changes to this project are documented here.

## [1.0.1] - 2026-05-30

### Changed
- Faster CLI startup and terminal output (no Rich Live redraw loop)
- `fixzed commands` for instant command reference
- Lazy imports for subcommands

### Fixed
- `--changed` no longer reviews entire repo when nothing changed
- Clear error when not in a git repository with `--changed`
- Single Ollama request for ping + model list

## [1.0.0] - 2026-05-30

### Added
- Initial release: `review`, `report`, `fix`, `init`, `status`, `models`
- Local Ollama integration, parallel reviews, caching, markdown/JSON reports
- npm/npx launcher and curl install script
