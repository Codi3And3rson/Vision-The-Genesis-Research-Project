"""Build complete byte-preserving Seed 0.54 ZIP, including inherited files."""
from __future__ import annotations
import hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'genesis_seed_0_54.zip'
MANIFEST='G054_FILE_MANIFEST.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 m=json.loads((ROOT/'G053_FILE_MANIFEST.json').read_text())
 assert len(m['files'])==597
 for n,h in m['files'].items():assert sha(ROOT/n)==h,('Inherited G053 changed',n)
 summary=json.loads((ROOT/'G054_REGRESSION_SUMMARY.json').read_text())
 assert summary['TOTAL']=={'status':'PASS','tests':1556}
 files={str(p.relative_to(ROOT)):sha(p) for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!=MANIFEST and not any(part in ('__pycache__','.pytest_cache','.git') for part in p.parts)}
 manifest={'release':'G-054','inherited_release':'G-053','count':len(files),'excluded':MANIFEST,'files':files}
 (ROOT/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
 with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n in sorted([*files,MANIFEST]):z.write(ROOT/n,n)
 with zipfile.ZipFile(OUT) as z:
  assert z.testzip() is None
  assert sorted(z.namelist())==sorted([*files,MANIFEST])
 return {'archive':str(OUT),'files':len(files)+1,'size_bytes':OUT.stat().st_size,
         'sha256':sha(OUT),'inherited_G053_files_verified':len(m['files'])+1}
if __name__=='__main__':print(json.dumps(build(),indent=2,sort_keys=True))
