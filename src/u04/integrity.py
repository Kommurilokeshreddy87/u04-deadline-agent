"""Hash helpers. SHA-256 is computed after converting CRLF to LF so Windows and Linux agree."""
import hashlib, json
from pathlib import Path

def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()

def verify_frozen(frozen_file, root) -> list:
    """Return a list of problems (empty list = all frozen files match their recorded hash)."""
    root = Path(root)
    rec = json.loads(Path(frozen_file).read_text(encoding="utf-8"))
    problems = []
    for rel, want in rec["files"].items():
        p = root / rel
        if not p.exists():
            problems.append(f"{rel}: missing")
        elif sha256_file(p) != want:
            problems.append(f"{rel}: hash differs (expected {want[:12]}..., got {sha256_file(p)[:12]}...)")
    return problems
