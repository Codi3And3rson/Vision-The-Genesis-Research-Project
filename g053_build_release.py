"""Build Genesis Seed 0.53 as a complete byte-preserving G-052 successor."""
from __future__ import annotations
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT.parent/'genesis_seed_0_53.zip'
MANIFEST='G053_FILE_MANIFEST.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build():
    inherited=json.loads((ROOT/'G052_FILE_MANIFEST.json').read_text())
    assert len(inherited['files'])==575
    for name,digest in inherited['files'].items():
        assert sha(ROOT/name)==digest,('Changed inherited G052 file',name)
    summary=json.loads((ROOT/'G053_REGRESSION_SUMMARY.json').read_text())
    assert summary['TOTAL']=={'tests':1494,'status':'PASS'}
    files={str(p.relative_to(ROOT)):sha(p) for p in sorted(ROOT.rglob('*'))
           if p.is_file() and p.name!=MANIFEST
           and not any(x in p.parts for x in ('__pycache__','.pytest_cache','.git'))}
    manifest={'release':'G-053','inherited_release':'G-052','excluded':MANIFEST,
              'count':len(files),'files':files}
    (ROOT/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    with zipfile.ZipFile(OUTPUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted([*files,MANIFEST]):z.write(ROOT/name,name)
    with zipfile.ZipFile(OUTPUT) as z:
        assert z.testzip() is None
        assert sorted(z.namelist())==sorted([*files,MANIFEST])
    return {'archive':str(OUTPUT),'file_count':len(files)+1,
            'size_bytes':OUTPUT.stat().st_size,'sha256':sha(OUTPUT),
            'inherited_G052_files_verified':len(inherited['files'])+1}
if __name__=='__main__':print(json.dumps(build(),indent=2,sort_keys=True))
