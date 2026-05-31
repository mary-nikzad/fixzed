# Releasing fixzed (open source)

Checklist to share fixzed publicly on GitHub and PyPI.

## 1. Create the GitHub repository

1. Create a new repo on GitHub, e.g. `mary-nikzad/fixzed`
2. Replace `mary-nikzad` everywhere in this project:
   - `README.md`, `CONTRIBUTING.md`
   - `src/fixzed/help_text.py`
   - `scripts/install.sh` (`FIXZED_REPO` default)
   - `npm/package.json` (`repository`, `bugs`, `homepage`)
   - `npm/bin/fixzed.js` (`REPO` git URL)
   - `pyproject.toml` (`[project.urls]`)

3. Push the code:

```bash
cd "/path/to/fixzed"
git init
git add .
git commit -m "Initial open source release"
git branch -M main
git remote add origin https://github.com/mary-nikzad/fixzed.git
git push -u origin main
```

4. On GitHub: **Settings → General** — enable Issues, optionally Discussions  
5. Add topics: `code-review`, `ollama`, `cli`, `local-llm`, `python`

## 2. Publish to PyPI (primary download for users)

1. Create accounts: [pypi.org](https://pypi.org), [test.pypi.org](https://test.pypi.org)
2. Check the name `fixzed` is free; if not, rename in `pyproject.toml` (e.g. `fixzed-cli`)
3. Build and upload:

```bash
source .venv/bin/activate
pip install build twine
python -m build
twine upload --repository testpypi dist/*   # optional dry run
twine upload dist/*
```

4. Verify:

```bash
pip install fixzed
fixzed --version
```

Users can then install with:

```bash
pip install fixzed
```

## 3. Optional: npm (npx)

Only needed if you want `npx fixzed`. Requires PyPI package or a working git URL in `npm/bin/fixzed.js`.

```bash
cd npm
npm login
npm publish --access public
```

## 4. Tag releases on GitHub

```bash
git tag v1.0.1
git push origin v1.0.1
```

Create a **GitHub Release** from the tag with notes from `CHANGELOG.md`.

## 5. What users should use

| Audience | Recommend |
|----------|-----------|
| Most developers | `pip install fixzed` |
| Want latest from git | `pip install git+https://github.com/mary-nikzad/fixzed.git` |
| No pip habit | `curl .../install.sh \| bash` |
| Node-heavy teams | `npx fixzed` (optional) |

## Version bumps

1. Update `version` in `pyproject.toml`, `src/fixzed/__init__.py`, `npm/package.json`
2. Add entry to `CHANGELOG.md`
3. Tag and publish PyPI + GitHub Release
