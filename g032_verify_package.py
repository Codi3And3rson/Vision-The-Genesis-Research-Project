"""Independent package manifest, native-history replay, and numerical verification."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from g032_junction import verify

ROOT=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check():
    m=json.loads((ROOT/'g032_manifest.json').read_text())
    for name, expected in m['files'].items():
        p=ROOT/name
        if not p.is_file() or sha(p)!=expected:
            raise AssertionError('Packaged file digest mismatch: '+name)
    for name, expected in m['inherited_python'].items():
        if sha(ROOT/name)!=expected:
            raise AssertionError('Inherited Python source changed: '+name)
    assert len(m['inherited_python'])==101
    assert sha(ROOT/'genesis_kernel.py')==m['founding_kernel_sha256']
    results=verify(ROOT/'g032_results.json')
    return {'manifest_files_verified':len(m['files']),
            'inherited_python_sources_unchanged':len(m['inherited_python']),
            'founding_kernel_sha256':m['founding_kernel_sha256'],
            'independent_experiment_verification':results}

if __name__=='__main__':print(json.dumps(check(),indent=2,sort_keys=True))
