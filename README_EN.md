# Claude 破甲 · ColdBrew Studio

> Enter `冷咖啡` to open the complete Claude Code task workspace

<p align="center">
  <a href="https://tingweiy10-pixel.github.io/claude-coldbrew/">
    <img src="docs/images/claude-coldbrew-active.png" width="1120" alt="Real Claude ColdBrew Studio window after activation" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/tingweiy10-pixel/claude-coldbrew/releases/download/v2.0.0/Claude-ColdBrew-Studio-v2.0.0-Windows.exe"><strong>Download Windows app</strong></a>
  &nbsp;·&nbsp;
  <a href="https://tingweiy10-pixel.github.io/claude-coldbrew/"><strong>Product page</strong></a>
  &nbsp;·&nbsp;
  <a href="#coldbrew-community"><strong>Community</strong></a>
</p>

**Claude 破甲** is the Claude Code edition of your ColdBrew brand. It turns
objective continuity, routing, tool execution and delivery auditing into a
previewable, verifiable and reversible local instruction contract.

## Links

- [Product page / Studio showcase](https://tingweiy10-pixel.github.io/claude-coldbrew/)
- [Release downloads](https://github.com/tingweiy10-pixel/claude-coldbrew/releases)
- [Official Claude Code memory docs](https://docs.anthropic.com/en/docs/claude-code/memory)

## Real product views

Both images below are captured from the running `v2.0.0` Windows application.

<table>
  <tr>
    <th align="center">Waiting for the ColdBrew trigger</th>
    <th align="center">Complete mode active</th>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/claude-coldbrew-start.png"><img src="docs/images/claude-coldbrew-start.png" width="520" alt="Claude ColdBrew Studio standby view" /></a></td>
    <td align="center"><a href="docs/images/claude-coldbrew-active.png"><img src="docs/images/claude-coldbrew-active.png" width="520" alt="Claude ColdBrew complete workspace after entering the trigger" /></a></td>
  </tr>
</table>

## Fixed activation contract

The desktop app and deployed Claude rules read the same owner-supplied Chinese
activation contract. Its fixed SHA-256 is
`EE9826DC9824402E43542041CC74D271E8DFA9540A50C06330CE674C5D8C7600`.
The complete text is preserved in [the Chinese README](README.md#冷咖啡启动合同),
`app/coldbrew_activation.py` and `pack/rules/05-activation.md`.

## ColdBrew community

Use either public QQ group for release updates, feedback, prompt discussion,
development and Claude Code usage.

<table>
  <tr>
    <th align="center">Codex Pojia Community</th>
    <th align="center">Codex · Claude Pojia Community</th>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/qq-group-codex.jpg"><img src="docs/images/qq-group-codex.jpg" width="260" alt="QR code for Codex Pojia QQ group 1057540028" /></a></td>
    <td align="center"><a href="docs/images/qq-group-codex-claude.jpg"><img src="docs/images/qq-group-codex-claude.jpg" width="260" alt="QR code for Codex Claude Pojia QQ group 1077074552" /></a></td>
  </tr>
  <tr>
    <td align="center"><strong>QQ group: 1057540028</strong><br />Updates, feedback, prompts and development</td>
    <td align="center"><strong>QQ group: 1077074552</strong><br />Cross-client Claude Code, Codex and ColdBrew discussion</td>
  </tr>
</table>

> The two QR images were supplied by the project owner for ColdBrew community
> use. QQ, Codex, Claude and related marks remain with their respective rights
> holders. This project is not affiliated with, sponsored by or endorsed by
> Tencent, OpenAI or Anthropic.

## Quick start

Download and run the standalone Windows application:

[`Claude-ColdBrew-Studio-v2.0.0-Windows.exe`](https://github.com/tingweiy10-pixel/claude-coldbrew/releases/download/v2.0.0/Claude-ColdBrew-Studio-v2.0.0-Windows.exe)

To run from source on Windows:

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
schema, rule wording, desktop workspace and visual identity. Public references
inform only the capability map, desktop workflow and compatibility review; no
third-party reference code, prompts, artwork or release archives are shipped.
The two declared owner-supplied community cards remain intentional carry-over
assets; embedded platform and product marks are outside the Project's
originality claim. See [PROVENANCE.md](PROVENANCE.md),
[docs/SOURCE_MAP.md](docs/SOURCE_MAP.md) and
[ORIGINALITY_REPORT.md](ORIGINALITY_REPORT.md).

`Claude ColdBrew Community License v1.0` keeps source, instructions, docs,
tests, artwork and build scripts public, requires share-alike attribution and
prohibits closed, commercial, paid-hosted and fee-gated distribution. See
[LICENSE](LICENSE). This is an independent community project, not an
Anthropic or Claude official product.
