"""G-027 read-only package checksums, founding laws and source provenance."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def filehash(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    manifest=json.loads((ROOT/'G027_FILE_MANIFEST.json').read_text())
    integrity=json.loads((ROOT/'SOURCE_INTEGRITY_0_27.json').read_text())
    for file in manifest['files']:
        f=ROOT/file['path'];assert f.is_file() and f.stat().st_size==file['size']
        assert filehash(f)==file['sha256'],f
    for file in integrity['inherited_python_files']:
        assert filehash(ROOT/file['path'])==file['sha256'],file['path']
    assert filehash(ROOT/'genesis_kernel.py')=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
    assert filehash(ROOT/'genesis_explorer.py')=='fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'
    assert len(integrity['inherited_python_files'])==85
    return {'verified':True,'package_files':len(manifest['files']),
            'inherited_python_files':len(integrity['inherited_python_files']),
            'founding_laws_unchanged':True}
if __name__=='__main__':
    print(json.dumps(verify(),sort_keys=True))
