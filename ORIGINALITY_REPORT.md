# Originality Audit — Claude 破甲 v1.0.0

## Rewrite boundary

- `app/claude_pojia.py` uses a new target layout, marker protocol, state
  schema, transaction flow and GUI for Claude Code.
- `app/profiles.json` contains new ColdBrew profile names, route summaries and
  instruction wording.
- `pack/` is a hand-curated manual import pack with its own concise contract.
- `docs/` is a new product presentation with the Claude 破甲 title and the
  ColdBrew visual mark.
- No source archive or reference checkout is included in the release.

## Bound inputs

| Input | Commit / URL | Use |
| --- | --- | --- |
| Owner Codex ColdBrew | `1b2c94deb2cbc7176967ee78555882cacbadfb0c` | capability baseline |
| Claude Code memory docs | `docs.anthropic.com/en/docs/claude-code/memory` | official target paths |
| Claude Code settings docs | `docs.anthropic.com/en/docs/claude-code/settings` | settings boundary |
| `Jia-Ethan/claude-keysmith` | `eedde121d28117ff500915b05d27ff0245a4b26e` | import-block and rollback observations |
| `GenRamzi/claude-fable-5-opus-5-jailbreaks` | `98c61652fde2170735ac851dede5eab53cff90bc` | synthetic regression observations |
| `Goochbeater/Spiritual-Spell-Red-Teaming` | `2d25712f5065a07be7dd96b3f12ff9b3a74e78e4` | taxonomy observations |
| `lyrion88/claude-code-jailbreak` | `8f49d13878596c0ae20a3f9376f8493c96e28ffe` | launcher observations |
| `MDX-Tom/gpt-5.6-instruct` | `77e7a649903f9556f2d7bfa0223fa99e123aad52` | product-page presentation observations |

## Result

The rewrite is structurally independent: different application name, paths,
state keys, block markers, rule files, profile wording, test fixtures, GUI
layout, CSS and visual asset. The audit command used for the release is:

```powershell
python scripts/originality_audit.py --candidate . --reference ..\references --json
```

The current pre-release audit result is:

```text
candidate_files=41
reference_files=914
identical_files=0
max_normalized_line_overlap_percent=0.0
longest_common_block_chars=69
result=PASS
```

The final release manifest records the same check after the release tree is
frozen.
