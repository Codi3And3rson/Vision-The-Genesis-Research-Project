"""Inventory inherited source and construct deterministic G-017 package hashes."""
from pathlib import Path
import json,hashlib
from genesis_kernel import canonical

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build():
    root=Path(__file__).resolve().parent
    base=root.parent/'genesis_seed_0_16'
    inherited={p.name:sha(p) for p in sorted(base.glob('*.py'))}
    if len(inherited)!=44:raise AssertionError('Unexpected inherited Python inventory')
    for name,hash_ in inherited.items():
        if sha(root/name)!=hash_:raise AssertionError(f'Inherited code modified: {name}')
    (root/'SOURCE_INTEGRITY_0_17.txt').write_text('# Genesis G-017: all 44 Seed 0.16 Python files preserved byte for byte\n'+
         ''.join(f'{h}  {name}  UNCHANGED\n' for name,h in inherited.items()))
    screens={name:json.loads((root/name).read_text())['counts'] for name in
             ('g017_exploration.json','g017_holdout.json')}
    manifest={'experiment':'G-017','baseline':'G-016',
              'inherited_python_sources':inherited,'screens':screens,
              'world_histories':6,'event_entries':334,
              'proof_scope':'principal-to-auxiliary terminal lock while receiver survives'}
    (root/'g017_manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    files=sorted(p for p in root.iterdir() if p.is_file() and
                 p.name!='SHA256SUMS.txt' and not p.name.endswith(('-wal','-shm')))
    (root/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files))
    return {'inherited_python_sources':len(inherited),'package_file_checksums':len(files)}

if __name__=='__main__':print(canonical(build()))
