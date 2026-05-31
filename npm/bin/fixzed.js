#!/usr/bin/env node
/**
 * npx fixzed — launches the Python CLI.
 * Fast paths: --version, commands (no pip check).
 */
const { spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const PKG = "fixzed";
const REPO =
  process.env.FIXZED_REPO ||
  "git+https://github.com/mary-nikzad/fixzed.git";

const FAST = new Set(["-v", "--version", "commands", "cmds", "help"]);

function log(msg) {
  process.stderr.write(`[fixzed] ${msg}\n`);
}

const PY_CHECK =
  "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)";

function tryPython(exe, prefix = []) {
  const r = spawnSync(exe, [...prefix, "-c", PY_CHECK], {
    stdio: ["ignore", "pipe", "ignore"],
  });
  return r.status === 0 ? { exe, prefix } : null;
}

function findPython() {
  if (process.platform === "win32") {
    for (const ver of ["3.12", "3.11", "3.10"]) {
      const p = tryPython("py", [`-${ver}`]);
      if (p) return p;
    }
    return tryPython("python3") || tryPython("python");
  }
  for (const cmd of [
    "python3.12",
    "python3.11",
    "python3.10",
    "python3",
    "python",
  ]) {
    const p = tryPython(cmd);
    if (p) return p;
  }
  return null;
}

function run(python, args, opts = {}) {
  return spawnSync(python.exe, [...python.prefix, ...args], {
    stdio: "inherit",
    ...opts,
  });
}

function isFast(argv) {
  const a = argv[2];
  return a && (FAST.has(a) || (a === "-v"));
}

function moduleWorks(python) {
  const r = run(python, ["-m", PKG, "--version"], {
    stdio: ["ignore", "pipe", "ignore"],
  });
  return r.status === 0;
}

function pipInstall(python, spec) {
  log(`Installing ${spec}…`);
  return run(python, ["-m", "pip", "install", "--upgrade", spec]);
}

function localRepoRoot() {
  return path.resolve(__dirname, "..", "..");
}

function useLocalDev(python) {
  const root = localRepoRoot();
  if (!fs.existsSync(path.join(root, "src", PKG, "cli.py"))) return false;
  const env = { ...process.env, PYTHONPATH: path.join(root, "src") };
  const r = spawnSync(
    python.exe,
    [...python.prefix, "-m", PKG, ...process.argv.slice(2)],
    { stdio: "inherit", env }
  );
  process.exit(r.status ?? 1);
}

function ensureInstalled(python) {
  if (process.env.FIXZED_DEV === "1") {
    useLocalDev(python);
  }
  if (moduleWorks(python)) return;

  if (pipInstall(python, PKG).status !== 0) {
    log("PyPI install failed, trying GitHub…");
    if (pipInstall(python, REPO).status !== 0) {
      log("Set FIXZED_DEV=1 in a cloned repo, or: pip install fixzed");
      process.exit(1);
    }
  }
  if (!moduleWorks(python)) {
    log("fixzed still not importable after install.");
    process.exit(1);
  }
}

function main() {
  const python = findPython();
  if (!python) {
    log("Python 3.10+ required — https://www.python.org/downloads/");
    process.exit(1);
  }

  const argv = process.argv;
  if (isFast(argv)) {
    const r = run(python, ["-m", PKG, ...argv.slice(2)]);
    process.exit(r.status ?? 1);
  }

  ensureInstalled(python);
  const r = run(python, ["-m", PKG, ...argv.slice(2)]);
  process.exit(r.status ?? 1);
}

main();
