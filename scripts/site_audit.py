#!/usr/bin/env python3
"""Verify ColdBrew marketing text, repository metadata and community cards."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DESCRIPTION = (
    "Claude 破甲 · 冷咖啡 / ColdBrew | 原创 Claude Code 指令增强与一键部署 "
    "Studio | QQ群：1057540028 / 1077074552"
)
GROUP_ASSETS = {
    "docs/images/qq-group-codex.jpg": {
        "group": "1057540028",
        "sha256": "D08B1436045644E6FC5FC95248CD9C2F93755CB448EF8F82C69E9B39CB453C4E",
        "size": (1284, 2283),
    },
    "docs/images/qq-group-codex-claude.jpg": {
        "group": "1077074552",
        "sha256": "3EF0AF1DECF0A3075C2ADC16AC369E5EDB0884C8DEB82D111188C50486C82746",
        "size": (1284, 2283),
    },
}
TEXT_REQUIREMENTS = {
    "README.md": (
        "冷咖啡社区",
        "1057540028",
        "1077074552",
        "docs/images/qq-group-codex.jpg",
        "docs/images/qq-group-codex-claude.jpg",
    ),
    "README_EN.md": (
        "ColdBrew community",
        "1057540028",
        "1077074552",
        "docs/images/qq-group-codex.jpg",
        "docs/images/qq-group-codex-claude.jpg",
    ),
    "docs/index.html": (
        "Claude 破甲 — 冷咖啡 / ColdBrew",
        'id="community"',
        "1057540028",
        "1077074552",
        "images/qq-group-codex.jpg",
        "images/qq-group-codex-claude.jpg",
        "v1.0.1",
    ),
    "THIRD_PARTY_NOTICES.md": (
        "65873ba3a5c0bd02fe6dab01dc56d8ae4921cc4d",
        GROUP_ASSETS["docs/images/qq-group-codex.jpg"]["sha256"],
        GROUP_ASSETS["docs/images/qq-group-codex-claude.jpg"]["sha256"],
    ),
    "RELEASE_NOTES_v1.0.1.md": ("1057540028", "1077074552", "site audit"),
    "scripts/release.py": (
        "docs/images/qq-group-codex.jpg",
        "docs/images/qq-group-codex-claude.jpg",
        '".jpg"',
    ),
}
SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="backslashreplace")


def jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    if not data.startswith(b"\xff\xd8"):
        return None
    offset = 2
    while offset + 8 < len(data):
        if data[offset] != 0xFF:
            offset += 1
            continue
        marker = data[offset + 1]
        offset += 2
        if marker in {0x01, 0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
            continue
        if offset + 2 > len(data):
            return None
        length = int.from_bytes(data[offset:offset + 2], "big")
        if length < 2 or offset + length > len(data):
            return None
        if marker in SOF_MARKERS and length >= 7:
            height = int.from_bytes(data[offset + 3:offset + 5], "big")
            width = int.from_bytes(data[offset + 5:offset + 7], "big")
            return width, height
        offset += length
    return None


def audit(root: Path) -> list[dict[str, str]]:
    checks: list[dict[str, str]] = []

    def record(ok: bool, target: str, detail: str) -> None:
        checks.append({"status": "PASS" if ok else "FAIL", "target": target, "detail": detail})

    for relative, required in TEXT_REQUIREMENTS.items():
        path = root / relative
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            record(False, relative, f"utf8-read:{exc.__class__.__name__}")
            continue
        record("\ufffd" not in text, relative, "no replacement character")
        record(re.search(r"\?{2,}", text) is None, relative, "no repeated ASCII question marks")
        for token in required:
            record(str(token) in text, relative, f"contains:{token}")

    metadata_path = root / ".github" / "repository-metadata.json"
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        record(False, ".github/repository-metadata.json", f"parse:{exc.__class__.__name__}")
    else:
        record(metadata.get("description") == EXPECTED_DESCRIPTION, "repository description", "exact UTF-8 source")
        record(metadata.get("homepage") == "https://tingweiy10-pixel.github.io/claude-coldbrew/", "repository homepage", "Pages URL")
        topics = metadata.get("topics", [])
        record(isinstance(topics, list) and "claude-code" in topics and "coldbrew" in topics, "repository topics", "core topics")

    for relative, expected in GROUP_ASSETS.items():
        path = root / relative
        try:
            data = path.read_bytes()
        except OSError as exc:
            record(False, relative, f"read:{exc.__class__.__name__}")
            continue
        digest = hashlib.sha256(data).hexdigest().upper()
        record(digest == expected["sha256"], relative, f"sha256:{digest}")
        dimensions = jpeg_dimensions(data)
        record(dimensions == expected["size"], relative, f"dimensions:{dimensions}")

    return checks


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    checks = audit(args.root.expanduser().resolve())
    failures = [check for check in checks if check["status"] == "FAIL"]
    if args.json:
        print(json.dumps({"ok": not failures, "checks": checks}, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for check in checks:
            print(f"{check['status']} {check['target']}: {check['detail']}")
        print(f"RESULT {'PASS' if not failures else 'FAIL'} ({len(checks)} checks)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
