"""Standard-library reproduction of native-born taps/relays and multi-readout traces."""
import json
from pathlib import Path
from g146_verify import replay,transport_replay
from g145_rendezvous import clone
import random

def main():
    a=json.loads(Path('g146_birth.json').read_text());b=json.loads(Path('g146_multi.json').read_text());t=json.loads(Path('g146_transport.json').read_text());x=next(r for r in a['rows'] if r['parent']=='264' and r['branch']==0 and r['mode']=='both');y=next(r for r in b['rows'] if r['pulse_count']==3)
    out=[]
    for r in (x,y):
        n=replay(r);u=clone(r['output']);rng=random.Random(146);peak=len(u.agents)
        for _ in range(2048):u.rewrite(*rng.choice(u.active_pairs()));peak=max(peak,len(u.agents));assert peak<=r['bound']
        out.append(dict(parent=r['parent'],branch=r['branch'],modules=len(r['modules']),native_sources=r['stats']['sources'],native_helpers=r['stats']['helpers'],readouts=r.get('pulse_count',1),replay_checks=n,root_upper_bound=r['bound'],random_steps=2048,random_peak=peak))
    print(json.dumps(dict(witnesses=out,transported_principals=transport_replay(t['rows'][0])),indent=2))
if __name__=='__main__':main()
