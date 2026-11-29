"""Create a full checksummed Genesis G-052 archive, preserving G-051 bytes."""
from __future__ import annotations
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT.parent/'genesis_seed_0_52.zip'
MANIFEST='G052_FILE_MANIFEST.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
    old=json.loads((ROOT/'G051_FILE_MANIFEST.json').read_text())
    assert len(old['files'])==554
    for name,value in old['files'].items():assert sha(ROOT/name)==value,('Changed inherited file',name)
    files={str(p.relative_to(ROOT)):sha(p) for p in sorted(ROOT.rglob('*'))
           if p.is_file() and p.name!=MANIFEST
           and not any(q in p.parts for q in ('__pycache__','.pytest_cache','.git'))
           and p.name!='G052_REGRESSION_RUNNER.pid'}
    manifest={'release':'G-052','inherited_release':'G-051','excluded':MANIFEST,
              'count':len(files),'files':files}
    (ROOT/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    with zipfile.ZipFile(OUTPUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted([*files,MANIFEST]):z.write(ROOT/name,name)
    with zipfile.ZipFile(OUTPUT) as z:
        assert z.testzip() is None
        assert sorted(z.namelist())==sorted([*files,MANIFEST])
    return {'archive':str(OUTPUT),'file_count':len(files)+1,'size_bytes':OUTPUT.stat().st_size,
            'sha256':sha(OUTPUT),'inherited_files_verified':555}
if __name__=='__main__':print(json.dumps(build(),indent=2,sort_keys=True))
