"""Create evidence inventory and reproducible SHA256SUMS after writing reports."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from genesis_kernel import canonical

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build():
    root=Path(__file__).resolve().parent
    baseline=root.parent/'genesis_seed_0_15'
    inherited={p.name:sha(p) for p in sorted(baseline.glob('*.py'))}
    assert len(inherited)==39
    for name,expected in inherited.items():
        assert sha(root/name)==expected,('Inherited source modified',name)
    (root/'SOURCE_INTEGRITY_0_16.txt').write_text('# G-016: all 39 Seed 0.15 Python sources unchanged\n'+''.join(
        f'{checksum}  {name}  UNCHANGED\n' for name,checksum in inherited.items()))
    reports={name:json.loads((root/name).read_text())['counts'] for name in
             ('g016_calibration.json','g016_holdout_a.json','g016_holdout_b.json')}
    manifest={'experiment':'G-016','baseline':'Genesis Seed 0.15',
              'inherited_python_sources':inherited,'screens':reports,
              'relay_worlds':8,'relay_journal_entries':27}
    (root/'g016_manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    paths=sorted(p for p in root.iterdir() if p.is_file()
                 and p.name!='SHA256SUMS.txt' and not p.name.endswith(('-wal','-shm')))
    (root/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in paths))
    return {'files':len(paths),'unchanged':len(inherited)}
if __name__=='__main__':print(canonical(build()))
