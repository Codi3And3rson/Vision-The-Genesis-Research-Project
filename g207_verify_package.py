"""Verify G-207 artifacts and every byte inherited from G-206."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT_HASH = "8e2a4cc0c10cd0f36fcc40dca08732531f75e4819ab602042421197ec15f3b9e"
KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"
MANIFEST = "G207_FILE_MANIFEST.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    return {p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST}


def inherited():
    parent = ROOT / "G206_FILE_MANIFEST.json"
    assert sha(parent) == PARENT_HASH, "Inherited manifest changed"
    old = json.loads(parent.read_bytes())["files"]
    for name, expected in old.items():
        assert sha(ROOT / name) == expected, f"Inherited artifact changed: {name}"
    assert sha(ROOT / "genesis_kernel.py") == KERNEL_HASH
    return old


def create_manifest():
    old = inherited()
    paths = inventory()
    additions = set(paths) - set(old) - {"G206_FILE_MANIFEST.json"}
    assert all("/" not in name and (name.startswith(("g207_", "test_g207"))
               or name in {"README_G207.md", "genesis_2_07_report.md"}) for name in additions), additions
    data = {"version": "G-207", "parent_manifest_sha256": PARENT_HASH,
            "files": {name: sha(path) for name, path in sorted(paths.items())}}
    (ROOT / MANIFEST).write_bytes((json.dumps(data, sort_keys=True, indent=2) + "\n").encode("utf-8"))


def verify():
    old = inherited()
    data = json.loads((ROOT / MANIFEST).read_bytes())
    assert data["version"] == "G-207" and data["parent_manifest_sha256"] == PARENT_HASH
    paths = inventory()
    assert set(paths) == set(data["files"]), "Package inventory differs"
    for name, path in paths.items():
        assert sha(path) == data["files"][name], f"Artifact changed: {name}"
    assert all(data["files"][name] == value for name, value in old.items())
    return {"files_verified": len(paths), "inherited_entries": len(old),
            "kernel_unchanged": True, "inherited_bytes_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-manifest", action="store_true")
    if parser.parse_args().create_manifest:
        create_manifest()
    print(json.dumps(verify(), indent=2))
