"""Produce a checksummed Genesis 0.51 archive without changing G-050 files."""
from __future__ import annotations
import hashlib
import json
import zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'genesis_seed_0_51.zip'
MANIFEST='G051_FILE_MANIFEST.json'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def build():
    inherited=json.loads((ROOT/'G050_FILE_MANIFEST.json').read_text())
    assert inherited['count']==533
    for name,hash_value in inherited['files'].items():
        assert sha(ROOT/name)==hash_value,('Inherited file modified',name)
    files={str(p.relative_to(ROOT)):sha(p) for p in sorted(ROOT.rglob('*'))
           if p.is_file() and not any(x in p.parts for x in ('__pycache__','.pytest_cache','.git'))
           and p.name!=MANIFEST}
    manifest={'release':'G-051','excluded':MANIFEST,'count':len(files),
              'inherited_release':'G-050','files':files}
    (ROOT/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted([*files,MANIFEST]):z.write(ROOT/name,arcname=name)
    with zipfile.ZipFile(OUT,'r') as z:
        assert z.testzip() is None
        assert sorted(z.namelist())==sorted([*files,MANIFEST])
    result={'release':'G-051','hashed_release_files':len(files),
            'zip_file_count':len(files)+1,'zip_bytes':OUT.stat().st_size,
            'sha256':sha(OUT),'path':str(OUT)}
    print(json.dumps(result,indent=2))
    return result

if __name__=='__main__':build()
