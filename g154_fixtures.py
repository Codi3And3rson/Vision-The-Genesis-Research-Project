"""Fresh arbitrary open/closed fixtures for the reflection translation."""
import json,random
from pathlib import Path
from g153_postpone import fixture
from g154_fold import lift

def main():
    rng=random.Random(154099);rows=[]
    for i in range(1024):
        root,tr=fixture(rng,i);a=lift(root,tr);a.update(index=i,quotient_root=root,quotient_trace=tr);rows.append(a)
    Path('g154_fixtures.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n');print(len(rows),sum(r['checks'] for r in rows),sum(r['native_steps'] for r in rows))
if __name__=='__main__':main()
