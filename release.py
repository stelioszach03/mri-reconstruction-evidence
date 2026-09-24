"""Verify the exact release allowlist before packaging; fail on extra files."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
IGNORED = {".git", "__pycache__", ".venv", "build"}


def verify(root=ROOT):
    manifest = json.loads((root / "release-manifest.json").read_text())
    expected = {entry["path"]: entry["sha256"] for entry in manifest["files"]}
    actual = set()
    patterns = [rb"gh[pousr]_[A-Za-z0-9]{20,}", rb"sk-or-v1-[A-Za-z0-9]{20,}", rb"rpa_[A-Za-z0-9]{20,}", rb"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----"]
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part in IGNORED for part in relative.parts) or str(relative) == "release-manifest.json":
            continue
        if path.is_symlink():
            raise ValueError("Symlink outside release contract: " + str(relative))
        if not path.is_file():
            continue
        key = relative.as_posix()
        actual.add(key)
        content = path.read_bytes()
        if key not in expected or hashlib.sha256(content).hexdigest() != expected[key]:
            raise ValueError("Unexpected or changed release file: " + key)
        if any(re.search(pattern, content) for pattern in patterns):
            raise ValueError("Potential credential in release file: " + key)
    if actual != set(expected):
        raise ValueError("Missing release files: " + ", ".join(sorted(set(expected) - actual)))
    return len(actual)


if __name__ == "__main__":
    try:
        print(f"Verified exact allowlist: {verify()} files; no matching credential patterns.")
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
