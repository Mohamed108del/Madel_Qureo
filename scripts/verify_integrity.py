"""Verify original project integrity against BASELINE_MANIFEST.sha256.json."""

import hashlib
import json
import sys
from pathlib import Path

ROOT_NATIVE = Path(__file__).resolve().parents[1]
ROOT_WORKSPACE = ROOT_NATIVE.parent
MANIFEST_PATH = ROOT_NATIVE / "documentation" / "BASELINE_MANIFEST.sha256.json"


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    mismatches = []
    for rel, meta in manifest.items():
        p = ROOT_WORKSPACE / rel
        if not p.exists():
            mismatches.append((rel, "MISSING"))
            continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != meta["sha256"]:
            mismatches.append((rel, "HASH_MISMATCH"))
    if mismatches:
        print("INTEGRITY CHECK FAILED:", mismatches)
        sys.exit(1)
    print(f"INTEGRITY CHECK PASSED: All {len(manifest)} original files match SHA-256 baseline.")


if __name__ == "__main__":
    main()
