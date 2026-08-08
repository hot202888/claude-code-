#!/usr/bin/env python3
"""Build and verify the Claude ColdBrew single-file Windows application."""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
APP_STEM = f"Claude-ColdBrew-Studio-v{VERSION}-Windows"
EXE_PATH = ROOT / "dist" / f"{APP_STEM}.exe"
HASH_PATH = ROOT / "dist" / f"{APP_STEM}.sha256"
ENTRY_PATH = ROOT / "app" / "claude_pojia.py"
PROFILE_PATH = ROOT / "app" / "profiles.json"
ICON_PATH = ROOT / "assets" / "coldbrew.ico"
WORK_PATH = ROOT / "build" / "pyinstaller-claude"
SPEC_PATH = ROOT / "build"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def require_windows() -> None:
    if os.name != "nt":
        raise RuntimeError("Windows EXE builds must run on Windows")


def pyinstaller_command() -> list[str]:
    required = (ENTRY_PATH, PROFILE_PATH, ROOT / "VERSION", ICON_PATH)
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise RuntimeError(f"Windows build inputs missing: {missing}")
    data_separator = os.pathsep
    return [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        APP_STEM,
        "--icon",
        str(ICON_PATH),
        "--paths",
        str(ROOT / "app"),
        "--add-data",
        f"{ROOT / 'VERSION'}{data_separator}.",
        "--add-data",
        f"{PROFILE_PATH}{data_separator}app",
        "--distpath",
        str(EXE_PATH.parent),
        "--workpath",
        str(WORK_PATH),
        "--specpath",
        str(SPEC_PATH),
        str(ENTRY_PATH),
    ]


def verify() -> tuple[str, int]:
    require_windows()
    if not EXE_PATH.is_file():
        raise RuntimeError(f"Windows application missing: {EXE_PATH}")
    data = EXE_PATH.read_bytes()
    if not data.startswith(b"MZ"):
        raise RuntimeError("Windows application does not have a PE header")
    if len(data) < 5_000_000:
        raise RuntimeError(f"Windows application is unexpectedly small: {len(data)} bytes")
    probe = subprocess.run(
        [str(EXE_PATH), "activate", "--trigger", "coldbrew-build-probe"],
        check=False,
        timeout=45,
    )
    if probe.returncode != 2:
        raise RuntimeError(f"Packaged CLI probe returned {probe.returncode}, expected 2")
    digest = sha256_file(EXE_PATH)
    expected_line = f"{digest}  {EXE_PATH.name}\n"
    if HASH_PATH.exists() and HASH_PATH.read_text(encoding="ascii") != expected_line:
        raise RuntimeError("Windows application checksum file does not match")
    return digest, len(data)


def build() -> tuple[str, int]:
    require_windows()
    EXE_PATH.parent.mkdir(parents=True, exist_ok=True)
    WORK_PATH.mkdir(parents=True, exist_ok=True)
    subprocess.run(pyinstaller_command(), cwd=ROOT, check=True)
    digest, size = verify()
    HASH_PATH.write_text(f"{digest}  {EXE_PATH.name}\n", encoding="ascii", newline="\n")
    digest, size = verify()
    return digest, size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "verify"))
    args = parser.parse_args(argv)
    digest, size = build() if args.command == "build" else verify()
    print(f"WINDOWS_APP={EXE_PATH}")
    print(f"WINDOWS_APP_BYTES={size}")
    print(f"WINDOWS_APP_SHA256={digest}")
    print(f"WINDOWS_{args.command.upper()}_EXIT=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
