"""G-035 release integrity, native event replay and independent complete recomputation."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from g035_active_carrier import verify as verify_experiment, KERNEL_SHA

ROOT = Path(__file__).resolve().parent

def hash_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check(full=False):
    inherited=json.loads((ROOT/'SOURCE_INTEGRITY_0_34.json').read_text())
    manifest=json.loads((ROOT/'G035_FILE_MANIFEST.json').read_text())
    assert hash_file(ROOT/'genesis_kernel.py') == KERNEL_SHA
    assert len(inherited['python_files']) == 111
    for name,sha in inherited['python_files'].items():
        assert (ROOT/name).is_file() and hash_file(ROOT/name)==sha, 'Inherited source modified: '+name
    for name,sha in manifest['files'].items():
        assert (ROOT/name).is_file() and hash_file(ROOT/name)==sha, 'Release file mismatch: '+name
    assert len(manifest['files']) == manifest['count']
    e=verify_experiment(ROOT/'g035_results.json',full=full)
    return {'founding_kernel_sha256':KERNEL_SHA,
            'inherited_python_preserved':len(inherited['python_files']),
            'release_file_checksums_passed':len(manifest['files']),
            'native_event_replay':e}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');a=p.parse_args()
    print(json.dumps(check(full=a.full),indent=2,sort_keys=True))
