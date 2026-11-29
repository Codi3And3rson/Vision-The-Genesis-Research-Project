"""One-edit structural mutation screen; observer never edits during execution."""
from g116_policy import *

def variants(u):
    wires=[(p,q) for p,q in u.wires.items() if p<q and p[1] and q[1]]
    for (a,b),(c,d) in combinations(wires,2):
        for es in (((a,c),(b,d)),((a,d),(b,c))):
            v=clone(u)
            for p in (a,b,c,d):del v.wires[p]
            for p,q in es:v.connect(p,q)
            v.validate();yield v,dict(type='auxiliary_switch',removed=[[a,b],[c,d]],added=es)
    for a in sorted(u.agents):
        for b in sorted(u.agents):
            if u.agents[a]=='gamma' and u.agents[b]=='delta':
                v=clone(u);v.agents[a],v.agents[b]=v.agents[b],v.agents[a];v.validate();yield v,dict(type='species_swap',agents=[a,b])

def experiment():
    rows=[];c=Counter();seen=set();orig=read('g115_certificates.json')['rows']
    original_keys={canon(clone(e['initial'])) for r in orig for e in r['period']}
    for i,r in enumerate(orig):
        u=clone(r['initial'])
        for v,edit in variants(u):
            c['raw']+=1;assert not passive(v)[0] and not free(v) and Counter(u.agents.values())==Counter(v.agents.values())
            k=canon(v)
            if k in seen or k in original_keys:c['duplicate']+=1;continue
            seen.add(k)
            if len(k)!=1:c['disconnected']+=1;continue
            c['connected']+=1;c[edit['type']]+=1
            growth=bool(mixed_cycle(v));c['initial_growth']+=growth
            p=path(v,steps=128,bound=128);c[p['status']]+=1
            # Replay projected observer prefix in full native state.
            w=clone(v);n=0
            for pair,wt,rule in p['trace']:
                assert w.rewrite(*pair)==rule;n+=wt;z,f,_=core_forest(w);assert len(f)==n;c['replay']+=1
            z,f,_=core_forest(w);assert canon(z)==canon(clone(p['terminal']))
            if p['status']=='flow_growth':
                cy=mixed_cycle(w);assert cy;pop=len(w.agents)
                for _ in range(8):cy,q=cycle_step(w,cy);c['growth_steps']+=1
                assert len(w.agents)==pop+16
            if p['status']=='terminal':assert not w.active_pairs()
            q=None
            if p['status'] not in ('terminal','flow_growth'):
                q=quotient(v,limit=512,bound=48);c['quotient_'+q['status']]+=1
            rows.append(dict(family=i,edit=edit,initial=v.state(),initial_growth=growth,classification=p,quotient=q))
        print(i,dict(c),flush=True)
    return dict(stats=dict(c),rows=rows)
if __name__=='__main__':write('g116_mutation.json',experiment())
