from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

CONFIG_DIR = Path.home() / ".config" / "fixzed"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

DEFAULT_IGNORE = [
    ".git",
    ".fixzed",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "__pycache__",
    ".venv",
    "venv",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "target",
    "coverage",
    ".next",
    ".nuxt",
    "*.min.js",
    "*.min.css",
    "*.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "Cargo.lock",
    "go.sum",
]

DEFAULT_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt",
    ".swift", ".c", ".h", ".cpp", ".hpp", ".cs", ".rb", ".php", ".lua",
    ".sh", ".bash", ".zsh", ".sql", ".vue", ".svelte", ".dart", ".scala",
    ".r", ".m", ".mm", ".yaml", ".yml", ".toml", ".json", ".md",
}


@dataclass
class FixzedConfig:
    ollama_host: str = "http://127.0.0.1:11434"
    model: str = "qwen2.5-coder:7b"
    fallback_models: list[str] = field(
        default_factory=lambda: [
            "deepseek-coder-v2:6.7b",
            "codellama:7b",
            "llama3.2:3b",
        ]
    )
    max_file_bytes: int = 48_000
    max_files_per_run: int = 200
    max_workers: int = 4
    temperature: float = 0.15
    context_window_hint: int = 8192
    ignore_patterns: list[str] = field(default_factory=lambda: list(DEFAULT_IGNORE))
    extensions: set[str] = field(default_factory=lambda: set(DEFAULT_EXTENSIONS))
    report_dir: str = ".fixzed/reports"
    cache_dir: str = ".fixzed/cache"
    timeout_seconds: float = 300.0
    review_depth: str = "deep"  # quick | standard | deep

    @classmethod
    def load(cls, path: Path | None = None) -> FixzedConfig:
        cfg_path = path or CONFIG_FILE
        data: dict[str, Any] = {}
        if cfg_path.exists():
            with cfg_path.open() as f:
                data = yaml.safe_load(f) or {}
        env_host = os.environ.get("FIXZED_OLLAMA_HOST")
        env_model = os.environ.get("FIXZED_MODEL")
        cfg = cls(
            ollama_host=env_host or data.get("ollama_host", cls.ollama_host),
            model=env_model or data.get("model", cls.model),
            fallback_models=data.get("fallback_models", cls().fallback_models),
            max_file_bytes=data.get("max_file_bytes", cls.max_file_bytes),
            max_files_per_run=data.get("max_files_per_run", cls.max_files_per_run),
            max_workers=data.get("max_workers", cls.max_workers),
            temperature=data.get("temperature", cls.temperature),
            ignore_patterns=data.get("ignore_patterns", list(DEFAULT_IGNORE)),
            extensions=set(data.get("extensions", list(DEFAULT_EXTENSIONS))),
            report_dir=data.get("report_dir", cls.report_dir),
            cache_dir=data.get("cache_dir", cls.cache_dir),
            timeout_seconds=data.get("timeout_seconds", cls.timeout_seconds),
            review_depth=data.get("review_depth", cls.review_depth),
        )
        return cfg

    def save(self, path: Path | None = None) -> Path:
        cfg_path = path or CONFIG_FILE
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "ollama_host": self.ollama_host,
            "model": self.model,
            "fallback_models": self.fallback_models,
            "max_file_bytes": self.max_file_bytes,
            "max_files_per_run": self.max_files_per_run,
            "max_workers": self.max_workers,
            "temperature": self.temperature,
            "ignore_patterns": self.ignore_patterns,
            "extensions": sorted(self.extensions),
            "report_dir": self.report_dir,
            "cache_dir": self.cache_dir,
            "timeout_seconds": self.timeout_seconds,
            "review_depth": self.review_depth,
        }
        with cfg_path.open("w") as f:
            yaml.dump(payload, f, default_flow_style=False, sort_keys=False)
        return cfg_path
