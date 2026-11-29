"""Rebuild the checksummed Genesis Seed 0.50 ZIP without editing inherited science."""
from __future__ import annotations
import hashlib
import json
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'genesis_seed_0_50.zip'
EXCLUDED={'G050_FILE_MANIFEST.json'}


def sha(p:Path):return hashlib.sha256(p.read_bytes()).hexdigest()


def build():
    inherited=json.loads((ROOT/'G049_FILE_MANIFEST.json').read_text())
    for name,hash_value in inherited['files'].items():
        assert sha(ROOT/name)==hash_value,('G049 baseline changed',name)
    files={str(p.relative_to(ROOT)):sha(p)
           for p in sorted(ROOT.rglob('*'))
           if p.is_file() and '__pycache__' not in p.parts
           and '.pytest_cache' not in p.parts
           and p.name not in EXCLUDED}
    mf={'release':'G-050','excluded':'G050_FILE_MANIFEST.json',
        'count':len(files),'inherited_release':'G-049',
        'files':files}
    (ROOT/'G050_FILE_MANIFEST.json').write_text(json.dumps(mf,indent=2,sort_keys=True)+'\n')
    with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted([*files,'G050_FILE_MANIFEST.json']):
            z.write(ROOT/name,arcname=name)
    with zipfile.ZipFile(OUT,'r') as z:
        assert z.testzip() is None
        assert sorted(z.namelist())==sorted([*files,'G050_FILE_MANIFEST.json'])
    result={'release':'G-050','manifest_file_count':len(files),
            'zip_file_count':len(files)+1,'zip_bytes':OUT.stat().st_size,
            'archive_path':str(OUT)}
    print(json.dumps(result,indent=2))
    return result

if __name__=='__main__':build()
