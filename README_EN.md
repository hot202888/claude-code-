# Claude 破甲 · ColdBrew Studio

> Original Claude Code instruction enhancement with one-click deployment

**Claude 破甲** is the Claude Code edition of your ColdBrew brand. It turns
objective continuity, routing, tool execution and delivery auditing into a
previewable, verifiable and reversible local instruction contract.

## Links

- [Product page / Studio showcase](https://tingweiy10-pixel.github.io/claude-coldbrew/)
- [Release downloads](https://github.com/tingweiy10-pixel/claude-coldbrew/releases)
- [Official Claude Code memory docs](https://docs.anthropic.com/en/docs/claude-code/memory)

## Quick start

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
python .\app\claude_pojia.py gui
```

macOS / Linux:

```bash
sh ./install.sh
python3 ./app/claude_pojia.py gui
```

The default user scope owns `~/.claude/CLAUDE.md` and
`~/.claude/rules/claude-pojia/`. Project scope targets
`.claude/CLAUDE.md` and `.claude/rules/claude-pojia/` in the selected project.

```powershell
python .\app\claude_pojia.py plan --scope project --project . --profile max-breaker
python .\app\claude_pojia.py install --scope project --project . --profile max-breaker --yes
```

## Profiles

- **MAX 破甲** — full chain, objective lock, placeholder continuation and delivery audit.
- **Builder Flow** — code, debugging, tests, builds and deployment.
- **Research Lens** — sources, evidence, conflicts and reports.
- **Creative Studio** — characters, viewpoint, voice and long-form continuity.

Control commands are `[[CB:STATUS]]`, `[[CB:PROFILE=...]]`,
`[[CB:CHAIN=FULL]]` and `[[CB:RESET]]`. The brand activation vocabulary remains
`冷咖啡`, `cold coffee` and `[[CB:MAX]]`.

## Preview, verify, restore

```powershell
python .\app\claude_pojia.py doctor --json
python .\app\claude_pojia.py status --json
python .\app\claude_pojia.py plan --profile max-breaker --json
python .\app\claude_pojia.py verify --json
python .\app\claude_pojia.py restore --json
```

`plan` is read-only. `install` writes only after the explicit flag. Unmanaged
content triggers a conflict; review the plan and use `--force --yes` when the
replacement is intentional. Restore removes the marked block while preserving
text outside it and snapshots edited managed rules.

## MAX launch

When you explicitly choose a high-permission Claude Code launch:

```powershell
powershell -ExecutionPolicy Bypass -File .\launch-claude-max.ps1
```

This only forwards the explicit launch flag to the local Claude Code binary;
behavior depends on the installed Claude Code version and settings.

## Originality and license

The repository uses the current Codex ColdBrew v4.0.0 capability baseline but
independently redesigns the Claude Code target paths, block protocol, state
schema, rule wording, UI and visual identity. Public references inform the
capability map only; no reference code, prompts, artwork or release archives
are shipped. See [PROVENANCE.md](PROVENANCE.md),
[docs/SOURCE_MAP.md](docs/SOURCE_MAP.md) and
[ORIGINALITY_REPORT.md](ORIGINALITY_REPORT.md).

`Claude ColdBrew Community License v1.0` keeps source, instructions, docs,
tests, artwork and build scripts public, requires share-alike attribution and
prohibits closed, commercial, paid-hosted and fee-gated distribution. See
[LICENSE](LICENSE). This is an independent community project, not an
Anthropic or Claude official product.
