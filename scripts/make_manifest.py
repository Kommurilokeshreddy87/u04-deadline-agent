#!/usr/bin/env python3
"""Create a SHA-256 manifest for the current U04 project tree.

Run from the repository root: python scripts/make_manifest.py
The manifest includes this script's own hash and excludes only the manifest
file itself, avoiding a self-referential hash.
"""
from __future__ import annotations
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "MANIFEST.sha256"
EXCLUDED = {MANIFEST.resolve()}

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    files = sorted(
        p for p in ROOT.rglob("*")
        if p.is_file()
        and p.resolve() not in EXCLUDED
        and ".git" not in p.parts
        and ".venv" not in p.parts
        and "__pycache__" not in p.parts
        and ".pytest_cache" not in p.parts
    )
    lines = [f"{sha256(path)}  {path.relative_to(ROOT).as_posix()}" for path in files]
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST.name}: {len(files)} files")
    print(f"scripts/make_manifest.py SHA-256: {sha256(Path(__file__).resolve())}")

if __name__ == "__main__":
    main()
