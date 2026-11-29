"""Targeted mutations around realizable multi-generation periods."""
from g122_lineage import *
from copy import deepcopy

def near_specs():
    rows=read('g122_lineage.json')['rows'];seen=set();rng=random.Random(122002)
    def emit(r,op):
        r['delays']=sorted(r['delays']);k=json.dumps(r,sort_keys=True)
        if k in seen:return None
        seen.add(k);return {**r,'operation':op,'group':'witness_neighborhood'}
    for row in rows:
        if row['index']>=3 or row['multiplier']>2:continue
        spec=row['spec'];n=len(spec['g']);slots=list(product(('d','g'),range(n)));old={(s,b):v for s,b,v in spec['delays']}
        variants=[]
        # Shift residence of one existing delayed slot by one period, or add a delayed slot.
        for slot in slots:
            for change in (-1,1):
                a=old.copy();a[slot]=a.get(slot,0)+change
                if a[slot]<0:continue
                r=deepcopy(spec);r['delays']=[[*s,v] for s,v in a.items() if v];variants.append((r,'delay_shift'))
        # Exchange the two consumers of a pair of birth slots, preserving type.
        for sp in ('g','d'):
            ix=list(combinations(range(n),2));rng.shuffle(ix)
            for a,b in ix[:min(12,len(ix))]:
                r=deepcopy(spec);r[sp][a],r[sp][b]=r[sp][b],r[sp][a];variants.append((r,'consumer_swap'))
        for r,op in variants:
            a=emit(r,op)
            if a:yield {**a,'source':row['index'],'multiplier':row['multiplier']}
    # 20 known small topologies, each with 2 extra delay increments on its own slots.
    for row in rows:
        if row['index']<3 or row['multiplier']!=1:continue
        spec=row['spec'];slots=list(product(('d','g'),range(4)))
        for s,t in [rng.sample(slots,2) for _ in range(3)]:
            r=deepcopy(spec);r['delays']=[[*s,1],[*t,1]];a=emit(r,'two_delay_small')
            if a:yield {**a,'source':row['index'],'multiplier':1}

def check(r):
    out=run(r)
    # Unrestricted controls on the same small neighborhood, to distinguish no topology from no clean topology.
    if r['multiplier']==1:
        st,ev,m=build(r);s=Solver();status,model=s.run(*encode(st,ev,m,False),timeout=1800);out['unrestricted']=status
        if status=='sat':
            u,trace,cert=materialize(st,ev,m,model);t=transducer(u,trace);cert['compensation']=exact(phase_graph(t),t['weights']);cert['replay']=repeat_fixed(cert,16);out['unrestricted_witness']=cert
    return out

def main():
    rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(check,near_specs(),chunksize=1)):
            rows.append(r);stats['cyclefree_'+r['status']]+=1;stats['operation_'+r['operation']]+=1
            if 'unrestricted' in r:stats['unrestricted_'+r['unrestricted']]+=1
            if i%20==19:print(i+1,dict(stats),flush=True)
    write('g122_near.json',dict(stats=dict(stats),rows=rows));print(dict(stats),flush=True)
if __name__=='__main__':main()
