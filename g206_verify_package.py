"""Verify the G-206 continuation and immutable G-205 inheritance."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT_HASH = "b82de20e51e2e70f2fa731f18b8f67905f8347e94eb6c7bc0614498c335efcc0"
KERNEL_HASH = "67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2"
MANIFEST = "G206_FILE_MANIFEST.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    return {p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST}


def inherited():
    parent = ROOT / "G205_FILE_MANIFEST.json"
    assert sha(parent) == PARENT_HASH, "Inherited manifest changed"
    old = json.loads(parent.read_text(encoding="utf-8"))["files"]
    for name, expected in old.items():
        assert sha(ROOT / name) == expected, f"Inherited artifact changed: {name}"
    assert sha(ROOT / "genesis_kernel.py") == KERNEL_HASH
    return old


def create_manifest():
    old = inherited()
    paths = inventory()
    additions = set(paths) - set(old) - {"G205_FILE_MANIFEST.json"}
    assert all("/" not in name and (name.startswith(("g206_", "test_g206"))
               or name in {"README_G206.md", "genesis_2_06_report.md"}) for name in additions), additions
    value = {"version": "G-206", "parent_manifest_sha256": PARENT_HASH,
             "files": {name: sha(path) for name, path in sorted(paths.items())}}
    (ROOT / MANIFEST).write_bytes((json.dumps(value, sort_keys=True, indent=2) + "\n").encode("utf-8"))


def verify():
    old = inherited()
    value = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    assert value["version"] == "G-206" and value["parent_manifest_sha256"] == PARENT_HASH
    paths = inventory()
    assert set(paths) == set(value["files"]), "Package inventory differs"
    for name, path in paths.items():
        assert sha(path) == value["files"][name], f"Artifact changed: {name}"
    assert all(value["files"][name] == expected for name, expected in old.items())
    return {"files_verified": len(paths), "inherited_entries": len(old),
            "kernel_unchanged": True, "inherited_bytes_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-manifest", action="store_true")
    if parser.parse_args().create_manifest:
        create_manifest()
    print(json.dumps(verify(), indent=2))
