# Security

## Reporting vulnerabilities

If you find a security issue, please **do not** open a public GitHub issue.

Email or DM the maintainer privately (add your contact in the GitHub repo profile once published), or use GitHub **Private vulnerability reporting** if enabled.

## Scope

fixzed runs entirely on your machine. It sends code to **local Ollama** only — not to fixzed servers (there are none).

You are responsible for:

- Which repos you review
- Which Ollama models you trust
- Reviewing AI-generated patches before applying them

## Best practices

- Do not commit API keys or secrets; fixzed may include snippets in reports under `.fixzed/`
- Add `.fixzed/` to `.gitignore` (already recommended in project docs)
- Treat `fixzed fix` output as untrusted until you verify it
