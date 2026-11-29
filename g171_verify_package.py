import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def verify():
    old=json.loads((ROOT/'G170_FILE_MANIFEST.json').read_text())['files'];new=json.loads((ROOT/'G171_FILE_MANIFEST.json').read_text())['files']
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='G171_FILE_MANIFEST.json'}
    assert actual==set(new),(actual-set(new),set(new)-actual)
    for k,v in new.items():assert hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v,k
    for k,v in old.items():assert new[k]==v,k
    assert new['genesis_kernel.py']=='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'
    return dict(files_verified=len(new),inherited_entries=len(old),kernel_unchanged=True)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
