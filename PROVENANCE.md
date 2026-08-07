# Provenance and Originality Record

## Owner baseline

The starting capability baseline is the owner's published Codex ColdBrew
release `v4.0.0`, commit `1b2c94deb2cbc7176967ee78555882cacbadfb0c`.
An immutable bundle was saved before this rewrite:

```text
backups/codex5.6-coldbrew-v4.0.0.bundle
SHA-256: A5A963427F99D51E77FED9FC2AF09AC627C1D36CEC446476238FB65E84A5A0A9
```

The new repository changes the target model from Codex TOML pointers to the
official Claude Code memory and rules surfaces. The block protocol, state
schema, profile wording, file layout, GUI and pages design were authored for
this repository.

## Capability absorption

The implementation absorbs capability ideas rather than source text: preview
first, atomic writes, scoped profiles, route receipts, hash verification,
rollback snapshots, bilingual docs, release reproducibility and a visible
product surface. No reference checkout is included in this repository or its
release archive.

## Public references reviewed

Exact commits and feature mapping are recorded in [`docs/SOURCE_MAP.md`](docs/SOURCE_MAP.md).
The review separated public facts, design decisions and open assumptions. The
reference material was not copied into implementation files, prompts, artwork
or packages.

## Audit method

`scripts/originality_audit.py` normalizes text files, removes interface-only
markers and reports exact-file matches, line overlap and longest common blocks.
It is a review aid, not a legal opinion. The release build excludes
`work/references/` and all temporary research material.
