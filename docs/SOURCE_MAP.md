# Source Map

This map records what was observed and what was authored. It is a provenance
record, not a copy list.

| Source | Observation | ColdBrew implementation |
| --- | --- | --- |
| Claude Code memory docs | `~/.claude/CLAUDE.md`, project `CLAUDE.md`, `.claude/rules/`, user rules | user/project `TargetLayout`, namespaced rules and preview plan |
| Claude Code settings docs | settings are hierarchical and separate from memory | installer leaves settings and credentials untouched |
| Owner Codex ColdBrew v4 | preview, atomic write, profile, verify, restore, release evidence | redesigned into Claude-specific marker and state contracts |
| Owner community cards, commit `65873ba3a5c0bd02fe6dab01dc56d8ae4921cc4d` | two owner-controlled QQ community cards | intentional byte-for-byte carry-over with fixed hashes recorded in `PROVENANCE.md` |
| `claude-keysmith` | recognizable import block, explicit scope, rollback | new `CLAUDE-POJIA` markers, separate transaction directory and hashes |
| `claude-fable-5-opus-5-jailbreaks` | synthetic cases and deterministic profile manager | local unit tests and profile contracts without provider API calls |
| `Spiritual-Spell-Red-Teaming` | route and red-team taxonomy | seven route labels, no copied prompt text |
| `claude-code-jailbreak` | one-click launcher and local integration | explicit MAX launcher plus reversible prompt deployment |
| `gpt-5.6-instruct` | bilingual presentation and release organization | new ColdBrew visual system, page interaction and docs |

## Independent decisions

- The ownership boundary is a marked block plus `rules/claude-pojia`; unrelated
  user text and unmanaged rules are preserved or snapshotted.
- The app does not edit Claude Code binaries, credentials, MCP configuration or
  network settings.
- A high-permission launch is opt-in through an explicit `--yes --bypass-permissions`
  path; the base install remains a local instruction enhancement.
- Release archives are deterministic and have an internal SHA-256 manifest.
