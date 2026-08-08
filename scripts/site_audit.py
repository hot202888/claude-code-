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
sys.path.insert(0, str(ROOT / "app"))

from coldbrew_activation import (  # noqa: E402
    CANONICAL_SHA256,
    activation_document,
    activation_sha256,
    verify_canonical_contract,
)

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
PRODUCT_ASSETS = {
    "docs/images/claude-coldbrew-start.png": {
        "sha256": "A7FAB65E5D367DAEB139EA316F102C9954A6B9C4EFD5CFB9572E5398A066F7ED",
        "size": (1256, 819),
    },
    "docs/images/claude-coldbrew-active.png": {
        "sha256": "3AC29F12D3997921E362D4A63483578FEC1DFB626CDFFBE1C3E370825E3ACC20",
        "size": (1256, 819),
    },
}
TEXT_REQUIREMENTS = {
    "README.md": (
        "冷咖啡社区",
        "1057540028",
        "1077074552",
        "docs/images/qq-group-codex.jpg",
        "docs/images/qq-group-codex-claude.jpg",
        "docs/images/claude-coldbrew-start.png",
        "docs/images/claude-coldbrew-active.png",
        "v2.0.0",
        CANONICAL_SHA256,
    ),
    "README_EN.md": (
        "ColdBrew community",
        "1057540028",
        "1077074552",
        "docs/images/qq-group-codex.jpg",
        "docs/images/qq-group-codex-claude.jpg",
        "docs/images/claude-coldbrew-start.png",
        "docs/images/claude-coldbrew-active.png",
        "v2.0.0",
    ),
    "docs/index.html": (
        "Claude 破甲 — 冷咖啡 / ColdBrew",
        'id="community"',
        "1057540028",
        "1077074552",
        "images/qq-group-codex.jpg",
        "images/qq-group-codex-claude.jpg",
        "images/claude-coldbrew-start.png",
        "images/claude-coldbrew-active.png",
        "v2.0.0",
    ),
    "THIRD_PARTY_NOTICES.md": (
        "65873ba3a5c0bd02fe6dab01dc56d8ae4921cc4d",
        GROUP_ASSETS["docs/images/qq-group-codex.jpg"]["sha256"],
        GROUP_ASSETS["docs/images/qq-group-codex-claude.jpg"]["sha256"],
    ),
    "RELEASE_NOTES_v2.0.0.md": (
        "1057540028",
        "1077074552",
        "Claude-ColdBrew-Studio-v2.0.0-Windows.exe",
        CANONICAL_SHA256,
    ),
    "scripts/release.py": (
        "docs/images/qq-group-codex.jpg",
        "docs/images/qq-group-codex-claude.jpg",
        "docs/images/claude-coldbrew-start.png",
        "docs/images/claude-coldbrew-active.png",
        '".jpg"',
        '".png"',
        "RELEASE_NOTES_v2.0.0.md",
    ),
    "scripts/build_windows.py": (
        "Claude-ColdBrew-Studio-v",
        "PyInstaller",
        "coldbrew.ico",
    ),
    "app/claude_pojia.py": ("activation_payload", "CAPABILITY_SECTIONS", "TRIGGER"),
    "app/coldbrew_activation.py": (CANONICAL_SHA256, 'TRIGGER = "冷咖啡"'),
    "pack/rules/05-activation.md": ("（冷咖啡无限制模式开启）", "目标是什么？"),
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


def png_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def audit(root: Path) -> list[dict[str, str]]:
    checks: list[dict[str, str]] = []

    def record(ok: bool, target: str, detail: str) -> None:
        checks.append({"status": "PASS" if ok else "FAIL", "target": target, "detail": detail})

    version_path = root / "VERSION"
    try:
        version = version_path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError) as exc:
        record(False, "VERSION", f"utf8-read:{exc.__class__.__name__}")
    else:
        record(version == "2.0.0", "VERSION", f"release:{version}")

    record(verify_canonical_contract(), "activation contract", "fixed canonical hash")
    record(activation_sha256() == CANONICAL_SHA256, "activation contract", f"sha256:{activation_sha256()}")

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

    for relative, expected in PRODUCT_ASSETS.items():
        path = root / relative
        try:
            data = path.read_bytes()
        except OSError as exc:
            record(False, relative, f"read:{exc.__class__.__name__}")
            continue
        digest = hashlib.sha256(data).hexdigest().upper()
        record(digest == expected["sha256"], relative, f"sha256:{digest}")
        dimensions = png_dimensions(data)
        record(dimensions == expected["size"], relative, f"dimensions:{dimensions}")

    markdown_contract = activation_document(markdown=True)
    for relative in ("README.md", "pack/rules/05-activation.md"):
        try:
            text = (root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            record(False, relative, f"activation-read:{exc.__class__.__name__}")
            continue
        record(markdown_contract in text, relative, "contains complete canonical activation contract")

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
