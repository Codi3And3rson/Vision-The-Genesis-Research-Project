"""Standalone replay of G-141 matched prospective pairing and noncommuting channels."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
ROOT=Path(__file__).resolve().parent

def replay(r,steps=2048):
    u=Universe.from_state(r['initial']);pops=[len(u.agents)]
    for q in r['sequence']:
        u.rewrite(*q);pops.append(len(u.agents))
    assert u.state()==r['output'] and pops==r['populations'];rng=random.Random(141)
    peak=len(u.agents)
    for _ in range(steps):
        opts=u.active_pairs();assert opts;u.rewrite(*rng.choice(opts));peak=max(peak,len(u.agents));assert peak<=r['output_bound']
    return dict(parent=r['parent'],signal=r.get('symbols',r.get('matching')),output=r['output_symbol'],daughter_ceiling=r['daughter_ceiling'],native_prefix=len(r['sequence']),random_steps=steps,random_peak=peak,root_upper_bound=r['root_upper_bound'])

def main():
    x=json.loads((ROOT/'g141_seed.json').read_text());print(json.dumps({k:[replay(r) for r in v] for k,v in x.items()},indent=2))
if __name__=='__main__':main()
