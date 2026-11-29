from g123_routing import *
from concurrent.futures import ProcessPoolExecutor

def controls():
    # All 69 prior fixed-boundary lineages. Prove no differing direct phase-parent matrix exists, and check existence.
    rows=[];stats=Counter()
    for r in read('g122_lineage.json')['rows']:
        spec=r['spec'];st,ev,m=build(spec);u=clone(r['initial']);T=len(ev);t=fixed_transducer(u,r['trace'],m);g=phase_graph(t)
        s,names=encode(st,ev,m,False,pin=u);s+='\n'+add_provenance(st,ev,m);solver=Solver()
        sat,_=solver.run(s,names,timeout=6000)
        # Raw direct phase-edges obtained by traversing boundary provenance; phase_graph ignores event transitive closure.
        terms=[f'(not h0_{i}_{j})' if g.has_edge(i,j) else f'h0_{i}_{j}' for i in range(T) for j in range(T)]
        diff,_=solver.run(s+'\n(assert '+OR(terms)+')',names,timeout=6000)
        assert sat=='sat' and diff=='unsat',(r['index'],r['multiplier'],sat,diff)
        rows.append(dict(index=r['index'],multiplier=r['multiplier'],phases=T,existence=sat,mismatch=diff,edges=g.number_of_edges(),gain=exact(g,t['weights'])['gain']))
        stats['controls']+=1;stats['phase_bits']+=T*T;stats['edges']+=g.number_of_edges()
    return dict(stats=dict(stats),rows=rows)

def specs():
    rng=random.Random(123001);seen=set()
    def emit(s,group):
        s=deepcopy(s);s['delays']=sorted(s['delays']);k=json.dumps(s,sort_keys=True)
        if k not in seen:seen.add(k);return dict(spec=s,group=group)
    # Realizable 8/12 event templates, plus targeted same-species swaps and delays.
    for r in read('g122_lineage.json')['rows']:
        if r['multiplier']==1:continue
        s=r['spec'];a=emit(s,'known_unrolled')
        if a:yield a
        if r['index']>=3 and r['index']%3:continue
        for sp in ['g','d']:
            q=deepcopy(s);a,b=rng.sample(range(len(q[sp])),2);q[sp][a],q[sp][b]=q[sp][b],q[sp][a];z=emit(q,'consumer_swap')
            if z:yield z
        q=deepcopy(s);slot=(rng.choice(['g','d']),rng.randrange(len(q['g'])));old={(a,b):c for a,b,c in q['delays']};old[slot]=old.get(slot,0)+1;q['delays']=[[*x,y] for x,y in old.items()];z=emit(q,'residence_shift')
        if z:yield z
    # Generate arbitrary routing assignments biased toward shorter residence, with alternating phase order.
    for T in (8,12):
        for k in range(24):
            order=list('MGMD'*(T//4)) if k%2 else list('M'*(T//2)+'G'*(T//4)+'D'*(T//4))
            n=T;g=list(range(n));d=g.copy();rng.shuffle(g);rng.shuffle(d)
            s=dict(order=order,g=g,d=d,delays=[],scaffold=[])
            if k%3==0:s['delays']=[[rng.choice(['g','d']),rng.randrange(n),1]]
            z=emit(s,'fresh')
            if z:yield z

def check(row):
    s=row['spec'];T=len(s['order']);# control query only on known and subset of mutations to manage budgets
    out={**row,'balanced':query(s,'balanced',timeout=2200)}
    if row['group']=='known_unrolled' or row['group']=='consumer_swap':out['any_return']=query(s,'any_return',timeout=1500)
    if row['group']=='known_unrolled':out['plain']=query(s,'plain',timeout=1500)
    return out

def main():
    rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as p:
        for i,r in enumerate(p.map(check,specs(),chunksize=1)):
            rows.append(r);stats['templates']+=1;stats[r['group']]+=1;stats['period_'+str(len(r['spec']['order']))]+=1
            for k in ('balanced','any_return','plain'):
                if k in r:stats[k+'_'+r[k]['status']]+=1
            if i%10==9:print(i+1,dict(stats),flush=True)
    write('g123_search.json',dict(stats=dict(stats),rows=rows));print(dict(stats),flush=True)
if __name__=='__main__':
    import sys
    if sys.argv[1:] == ['controls']:
        r=controls();write('g123_controls.json',r);print(r['stats'],flush=True)
    else:main()
