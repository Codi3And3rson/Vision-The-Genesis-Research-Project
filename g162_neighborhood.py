"""Restoration searches from roots with a known ledger witness and saturation obstruction."""
from g162_multicut import *

def inactive(v):
    return sum(v.wires[a,0][1]!=0 or v.wires[a,0][0]==a for a in v.agents)

def saturation(r):
    u=clone(r['root']);D=clone(r['donor']);O=set(D.agents);outside=set(u.agents)-O;rows=[]
    for t in r['trials']:
        tr=[tuple(p) for p in t['trace']];assert set(tr)<=set(u.active_pairs());assert len(set(x for p in tr for x in p))==2*len(tr) and set(x for p in tr for x in p)==outside
        assert not O.intersection(outside);v=clone(u);created=set()
        for p in tr:
            n=v.next_id;v.rewrite(*p);created.update(range(n,v.next_id))
        assert set(v.agents)-O==created and O in components(v);R=sub(v,created)
        assert all(i!=0 and x in created for a in created for x,i in [R.wires[a,1],R.wires[a,2]])
        assert inactive(R)==0 and inactive(u)>0 and mapping(u,R) is None
        rows.append(dict(parent_inactive=inactive(u),remainder_inactive=inactive(R),daughter_inactive=inactive(D),all_non_donor_consumed=True,no_birth_consumed=True))
    return rows

def run():
    z=load('g162_controls.json');proof=[saturation(r) for r in z['rows']];total=collections.Counter();rows=[]
    for i in range(0,len(z['rows']),4):
        r=z['rows'][i];u=clone(r['root']);D=clone(r['donor']);s=protected_search(u,D,cap=350,preferred=r['trials'][0]['trace']);assert s['stats'].get('closed_17',0)+s['stats'].get('closed_21',0)>0;total.update(s['stats']);total.update(cases=1,complete=int(s['complete']));rows.append(dict(control_index=i,**s))
    return dict(totals=dict(total),rows=rows,cap=350,saturation=proof)
if __name__=='__main__':
    z=run();save('g162_neighborhood.json',z);print(z['totals'],flush=True)
