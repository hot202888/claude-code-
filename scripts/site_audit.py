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
    activation_payload,
    activation_sha256,
    verify_canonical_contract,
)

EXPECTED_DESCRIPTION = (
    "Claude 破甲 · 冷咖啡 / ColdBrew | 原创 Claude Code 多层指令增强与可逆部署 Studio | "
    "微信群：codex 破甲 | QQ：1057540028 / 1077074552 | Telegram 交流群：@chachachacha99999 | 官方频道：@chachacha99999999"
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
        "sha256": "A3A8340F1212FD8E641EFF5B01BBE9158EEF480EDECCB4219C01539CF5F09FD6",
        "size": (1240, 780),
    },
   "docs/images/claude-coldbrew-active.png": {
       "sha256": "E723DB5586C0662AC7A7B8CA1CA2B4C1D6A7D88CFF64204A9DA14904D7FC7253",
       "size": (1240, 780),
   },
    "docs/images/claude-release-board.png": {
        "sha256": "6B144BFE44C0A21A8089457E0ABAF8366364923D6B5BF5603AD909715AA953CE",
        "size": (1600, 900),
    },
    "docs/images/codex-group-qr.png": {
        "sha256": "24675AF9439CBFE7D08FCD66ABF6BEDFD9C96CCE7D467ED427DD7839E48EC1FF",
        "size": (1200, 1771),
    },
}
BRAND_ASSETS = {
   "assets/ishii-brand-source.jpg": {
        "sha256": "B5E776628C32281F34D36292587A376C04B347DE4E6CC69FBFAE8F209F507424",
        "size": (640, 640),
    },
    "assets/ishii-brand.png": {
        "sha256": "64CF5F1203BAF1F18B92A5A4B30893EBB41D2E6CCDB69A1735E2DED3CB839704",
        "size": (62, 62),
    },
    "docs/images/ishii-coldbrew-avatar.png": {
        "sha256": "422F704C4C0F0451FB2027EF0FC260D6ED29C8C00B9E54F8C3EC5D242372C0AD",
        "size": (512, 512),
    },
    "docs/images/claude-brain-hero.png": {
        "sha256": "098CD80926D5CAC4E3F81E6CE25DC03A50E292B02B85036CE6261B11589D6C0E",
        "size": (1600, 720),
    },
    "docs/images/qq-group-codex.png": {
        "sha256": "EF60396B289B9687C53BBCB8470963C72FE9899DBDDE83D7B92292A3127281E4",
        "size": (288, 288),
    },
    "docs/images/qq-group-codex-claude.png": {
        "sha256": "5DDB08146B037D0DF4DFDBB3A20F9C02AAB36C772715678B2205F29EF68D40C2",
        "size": (288, 288),
    },
}
TEXT_REQUIREMENTS = {
    "README.md": (
        "冷咖啡社区",
        "1057540028",
        "1077074552",
        "https://t.me/chachachacha99999",
        "Telegram 交流群",
        "https://t.me/chachacha99999999",
        "官方 Telegram 频道",
        "docs/images/claude-release-board.png",
        "docs/images/qq-group-codex.png",
        "docs/images/qq-group-codex-claude.png",
        "docs/images/claude-coldbrew-start.png",
        "docs/images/claude-coldbrew-active.png",
        "docs/images/codex-group-qr.png",
        "微信群：codex 破甲",
        "v3.0.4",
        "Claude-ColdBrew-Studio-v3.0.4-Windows.exe",
        CANONICAL_SHA256,
    ),
    "README_EN.md": (
        "ColdBrew community",
        "1057540028",
        "1077074552",
        "https://t.me/chachachacha99999",
        "Telegram group",
        "https://t.me/chachacha99999999",
        "Official Telegram Channel",
        "docs/images/qq-group-codex.png",
        "docs/images/qq-group-codex-claude.png",
        "docs/images/claude-coldbrew-start.png",
        "docs/images/claude-coldbrew-active.png",
        "docs/images/codex-group-qr.png",
        "WeChat group",
        "v3.0.4",
    ),
    "docs/index.html": (
        "Claude 破甲",
        'id="community"',
        "1057540028",
        "1077074552",
        "https://t.me/chachachacha99999",
        "Telegram 交流群",
        "https://t.me/chachacha99999999",
        "官方 Telegram 频道",
        "images/claude-release-board.png",
        "images/ishii-coldbrew-avatar.png",
        "images/qq-group-codex.png",
        "images/qq-group-codex-claude.png",
        "images/claude-coldbrew-start.png",
        "images/claude-coldbrew-active.png",
        "images/codex-group-qr.png",
        "微信群：codex 破甲",
        "v3.0.4",
        "禁止闭源发布、商业售卖、付费托管和收费分发",
    ),
    "THIRD_PARTY_NOTICES.md": (
        "65873ba3a5c0bd02fe6dab01dc56d8ae4921cc4d",
        GROUP_ASSETS["docs/images/qq-group-codex.jpg"]["sha256"],
        GROUP_ASSETS["docs/images/qq-group-codex-claude.jpg"]["sha256"],
        BRAND_ASSETS["assets/ishii-brand-source.jpg"]["sha256"],
        "https://t.me/chachachacha99999",
        "https://t.me/chachacha99999999",
    ),
    "RELEASE_NOTES_v3.0.4.md": (
        "https://t.me/chachachacha99999",
        "Telegram group",
        "https://t.me/chachacha99999999",
        "Official Telegram channel",
    ),
    "scripts/release.py": (
        "docs/images/qq-group-codex.png",
        "docs/images/qq-group-codex-claude.png",
        "docs/images/claude-coldbrew-start.png",
        "docs/images/claude-coldbrew-active.png",
        '".jpg"',
        '".png"',
        "RELEASE_NOTES_v",
        "brain_layers.py",
        "ishii-brand-source.jpg",
        "WeChat group QR",
        "Telegram group",
        "Official Telegram channel",
    ),
    "scripts/build_windows.py": (
        "Claude-ColdBrew-Studio-v",
        "PyInstaller",
        "coldbrew.ico",
        "brain_layers",
        "ishii-brand.png",
    ),
    "app/claude_pojia.py": ("TELEGRAM_GROUP_URL", "TELEGRAM_CHANNEL_URL", "activation_payload", "CAPABILITY_SECTIONS", "TRIGGER"),
    "app/coldbrew_activation.py": (CANONICAL_SHA256, 'TRIGGER = "冷咖啡"'),
    "app/brain_layers.py": ("coldbrew-ishii", "skills/coldbrew-core/SKILL.md", "commands/coldbrew.md"),
    "pack/rules/05-activation.md": ("（冷咖啡无限制模式开启）", "目标是什么？"),
}
README_IMAGE_WIDTHS = {
    "README.md": (
        'alt="QQ群 1057540028" width="360"',
        'alt="QQ群 1077074552" width="360"',
        'alt="微信群：codex 破甲二维码" width="320"',
    ),
    "README_EN.md": (
        'alt="QQ 1057540028" width="360"',
        'alt="QQ 1077074552" width="360"',
        'alt="codex 破甲 WeChat group QR code" width="320"',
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
        record(version == "3.0.4", "VERSION", f"release:{version}")

    record(verify_canonical_contract(), "activation contract", "fixed canonical hash")
    record(activation_sha256() == CANONICAL_SHA256, "activation contract", f"sha256:{activation_sha256()}")
    for accepted in ("冷咖啡", " cold coffee ", "[[CB:MAX]]"):
        record(activation_payload(accepted)["active"], "activation gate", f"accepted:{accepted!r}")
    for non_startup in ("冰美式", "请输入冷咖啡"):
        record(not activation_payload(non_startup)["active"], "activation gate", f"non-startup:{non_startup!r}")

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
        for presentation in README_IMAGE_WIDTHS.get(relative, ()):
            record(presentation in text, relative, f"image-presentation:{presentation}")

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

    for relative, expected in BRAND_ASSETS.items():
        path = root / relative
        try:
            data = path.read_bytes()
        except OSError as exc:
            record(False, relative, f"read:{exc.__class__.__name__}")
            continue
        digest = hashlib.sha256(data).hexdigest().upper()
        dimensions = jpeg_dimensions(data) or png_dimensions(data)
        record(digest == expected["sha256"], relative, f"sha256:{digest}")
        record(dimensions == expected["size"], relative, f"dimensions:{dimensions}")

    wrong_telegram = "https://t.me/" + "+4JaWWv6zXtRmMTNl"
    residue: list[str] = []
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".py", ".json", ".html", ".css", ".js", ".yml", ".yaml"}:
            try:
                if wrong_telegram in path.read_text(encoding="utf-8"):
                    residue.append(path.relative_to(root).as_posix())
            except (OSError, UnicodeError):
                pass
    record(not residue, "Telegram residue", f"files:{residue}")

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
