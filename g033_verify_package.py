"""G-033 SHA-256 archive checks plus independently recomputed experiment."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from g033_factoring import verify

ROOT=Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check():
    manifest=json.loads((ROOT/'g033_manifest.json').read_text())
    for name,expected in manifest['files'].items():
        path=ROOT/name
        if not path.is_file() or sha(path)!=expected:
            raise AssertionError(f'G-033 file checksum mismatch: {name}')
    for name,expected in manifest['inherited_python'].items():
        if sha(ROOT/name)!=expected:
            raise AssertionError(f'Inherited Python changed: {name}')
    assert len(manifest['inherited_python'])==104
    assert sha(ROOT/'genesis_kernel.py')==manifest['founding_kernel_sha256']
    result=verify(ROOT/'g033_results.json')
    return {'verified_file_checksums':len(manifest['files']),
            'inherited_python_unchanged':len(manifest['inherited_python']),
            'founding_kernel_sha256':manifest['founding_kernel_sha256'],
            'independent_experiment_verification':result}

if __name__=='__main__':
    print(json.dumps(check(),indent=2,sort_keys=True))
