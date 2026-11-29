"""Verify G-205 and every inherited G-204 artifact without modifying evidence."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT_HASH = "a0793125a2fbc12e66acbdbf4110090911a03b3b8e574d3d306cc82374c9ac7b"
KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"
MANIFEST = "G205_FILE_MANIFEST.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    return {p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST}


def inherited():
    parent = ROOT / "G204_FILE_MANIFEST.json"
    assert sha(parent) == PARENT_HASH, "Inherited manifest changed"
    files = json.loads(parent.read_text(encoding="utf-8"))["files"]
    for name, expected in files.items():
        assert sha(ROOT / name) == expected, f"Inherited artifact changed: {name}"
    assert sha(ROOT / "genesis_kernel.py") == KERNEL_HASH
    return files


def create_manifest():
    old = inherited()
    paths = inventory()
    additions = set(paths) - set(old) - {"G204_FILE_MANIFEST.json"}
    assert all("/" not in p and (p.startswith(("g205_", "test_g205"))
               or p in {"README_G205.md", "genesis_2_05_report.md"}) for p in additions), additions
    data = {"version": "G-205", "parent_manifest_sha256": PARENT_HASH,
            "files": {name: sha(p) for name, p in sorted(paths.items())}}
    (ROOT / MANIFEST).write_bytes((json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8"))


def verify():
    old = inherited()
    data = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    assert data["version"] == "G-205" and data["parent_manifest_sha256"] == PARENT_HASH
    paths = inventory()
    assert set(paths) == set(data["files"]), "Package file inventory differs"
    for name, path in paths.items():
        assert sha(path) == data["files"][name], f"Artifact changed: {name}"
    assert all(data["files"][name] == value for name, value in old.items())
    return {"files_verified": len(paths), "inherited_entries": len(old),
            "kernel_unchanged": True, "inherited_bytes_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-manifest", action="store_true",
                        help="Seal G-205 additions after checking every inherited hash")
    if parser.parse_args().create_manifest:
        create_manifest()
    print(json.dumps(verify(), indent=2))
