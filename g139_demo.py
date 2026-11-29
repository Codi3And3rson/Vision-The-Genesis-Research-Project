"""Standalone demonstration of parent-driven pairing transfer, standard library only."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
ROOT=Path(__file__).resolve().parent

def run():
    rows=json.loads((ROOT/'g139_seed.json').read_text())['rows'];out=[]
    for r in rows:
        u=Universe.from_state(r['initial']);pops=[len(u.agents)];relay=set(r['relays']);assert not any(relay&set(p) for p in u.active_pairs())
        for k,p in enumerate(r['sequence']):
            assert tuple(p) in u.active_pairs();u.rewrite(*p);pops.append(len(u.agents))
            if k<r.get('prefix_count',0):assert not any(relay&set(p) for p in u.active_pairs())
        assert u.state()==r['output'] and pops==r['populations']
        parent=Universe.from_state(r['parent_after']);m={int(k):v for k,v in r['parent_mapping'].items()};group={m[k] for k in parent.agents}
        assert {k:u.agents[k] for k in group}=={m[k]:v for k,v in parent.agents.items()}
        assert {a:b for a,b in u.wires.items() if a[0] in group}=={(m[a],i):(m[b],j) for (a,i),(b,j) in parent.wires.items()}
        rng=random.Random(139);peak=len(u.agents);membership={k:int(k in group) for k in u.agents};counts=[0,0]
        for _ in range(4096):
            ps=u.active_pairs();assert ps;p=rng.choice(ps);g=membership[p[0]];assert membership[p[1]]==g;n=u.next_id;u.rewrite(*p)
            for a in p:del membership[a]
            for a in range(n,u.next_id):membership[a]=g
            counts[g]+=1;assert all(membership[a[0]]==membership[b[0]] for a,b in u.wires.items());peak=max(peak,len(u.agents));assert peak<=r['output_bound']
        out.append(dict(parent=r['parent_id'],signal=r['symbol'],parent_prefix=r.get('prefix_count',0),construction_steps=len(r['sequence']),population=pops,daughter_recurrent_ceiling=r['daughter_product_ceiling'],root_upper_bound=r['root_upper_bound'],random_peak=peak,parent_steps=counts[1],daughter_steps=counts[0]))
    return out
if __name__=='__main__':print(json.dumps(run(),indent=2))
