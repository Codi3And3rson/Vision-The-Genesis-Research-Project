"""Regenerate G-015 integrity manifests; run only after editing report/source."""
import json,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
ignore={'g015_manifest.json','SHA256SUMS.txt','create_g015_manifest.py'}
files=[f for f in base.iterdir() if f.is_file() and f.name not in ignore and not f.name.endswith(('-wal','-shm'))]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
manifest={'format':'genesis-g015-integrity-1','scientific_status':'finite externally scheduled live transduction, not self-maintenance',
          'counts':{'configurations':1536,'two_consecutive':7,'three_consecutive':0},
          'files':{f.name:sha(f) for f in sorted(files)}}
(base/'g015_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
all_files=sorted(f for f in base.iterdir() if f.is_file() and f.name!='SHA256SUMS.txt' and not f.name.endswith(('-wal','-shm')))
(base/'SHA256SUMS.txt').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in all_files))
print('manifest_entries',len(files),'sha256sum_files',len(all_files))
