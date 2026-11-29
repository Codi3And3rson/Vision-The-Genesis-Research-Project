"""Free-port monotonicity, complete binary free-preserving inverse grammar,
and exact one-step reverse frontier joined with bounded forward layers.
The inverse grammar enumerates disconnected predecessors too; forward layer
bounds are explicit and an unsuccessful search is not a proof of nonrecurrence.
"""
from g101_inverse import *

def freeports(u):return sum(ARITY[k]+1 for k in u.agents.values())-len(u.wires)

def ann_complete(t):
    """All binary annihilation predecessors with unchanged free-port count,
    modulo fresh IDs. Covers independent slots, one internal aux wire and
    detached, fully wired pairs. No other old internal wire pattern exists.
    """
    es=edges(t);fs=[(a,p) for a,k in sorted(t.agents.items()) for p in range(ARITY[k]+1) if (a,p) not in t.wires]
    # Zero internal aux wires, both splice slots have at least one external endpoint.
    for v,p in inverse_ann(t):
        if freeports(v)==freeports(t):yield v,p,'independent'
    a,b=t.next_id,t.next_id+1
    aux=[(a,1),(a,2),(b,1),(b,2)]
    def base(k,cut=None):
        v=Universe(capacity=256,fuel=1000000,agents=dict(t.agents),next_id=b+1)
        v.agents[a]=v.agents[b]=k;v.connect((a,0),(b,0))
        for x,y in es:
            if (x,y)!=cut:v.connect(x,y)
        return v
    for k in ('gamma','delta'):
        for x,y in combinations(aux,2):
            rem=[p for p in aux if p not in (x,y)]
            for e in es:
                for z in (e,e[::-1]):
                    v=base(k,e);v.connect(x,y)
                    for p,q in zip(rem,z):v.connect(p,q)
                    yield v,(a,b),'internal_one'
            for p in fs:
                for q in rem:
                    v=base(k);v.connect(x,y);v.connect(p,q);yield v,(a,b),'internal_one'
        for matching in (([(aux[0],aux[1]),(aux[2],aux[3])]),([(aux[0],aux[2]),(aux[1],aux[3])]),([(aux[0],aux[3]),(aux[1],aux[2])])):
            v=base(k)
            for x,y in matching:v.connect(x,y)
            yield v,(a,b),'internal_two'

def full_inverse(t):
    root=canon(t);ks={};c=Counter()
    for v,p in inverse_comm(t):
        v.capacity=256;v.fuel=1000000
        assert freeports(v)==freeports(t)
        k=canon(v)
        if k not in ks:
            w=fork(v);assert w.rewrite(*p)=='gamma-delta' and canon(w)==root
            ks[k]=(v,p,'commutation');c['commutation']+=1
    for v,p,mode in ann_complete(t):
        assert freeports(v)==freeports(t)
        c['labelled_'+mode]+=1
        # One internal auxiliary wire may join two independent splice slots
        # or close one slot. Native round-trip guards the construction.
        w=fork(v);w.rewrite(*p)
        if canon(w)!=root:c['invalid']+=1;continue
        k=canon(v)
        if k not in ks:ks[k]=(v,p,mode);c[mode]+=1
    return ks,c

def exact_join(s,forward_depth=15,bound=24,limit=180):
    t=fresh(s);root=canon(t);rev,ic=full_inverse(t);f=freeports(t)
    front={root:(t,[])};cnt=Counter();returns={};depths=[]
    for d in range(forward_depth+1):
        nxt={};depths.append(len(front))
        for k,(u,prefix) in front.items():
            cnt['states']+=1
            L=d+1
            if L>=8 and L%4==0 and k in rev:
                end,ps,rs,peak=path_between(t,prefix+[root]);c=Counter(rs);assert c=={'gamma-delta':L//2,'gamma-gamma':L//4,'delta-delta':L//4}
                assert all(freeports(x)==f for x in (t,u,end));m=mapping(t,end);assert m and verify_mapping(t,end,m)
                cnt['meetings']+=1
                if L not in returns:returns[L]=dict(length=L,mode=rev[k][2],pairs=ps,rules=rs,peak=peak,terminal=end.state(),mapping=m)
            if d==forward_depth:continue
            for p in u.active_pairs():
                v=fork(u);v.rewrite(*p);cnt['edges']+=1;fv=freeports(v);assert fv<=f
                if fv<f:cnt['free_loss_pruned']+=1;continue
                if len(v.agents)>bound:cnt['overflow_edges']+=1;continue
                h=canon(v)
                if h in nxt:continue
                if len(nxt)>=limit:cnt['layer_omitted']+=1;continue
                nxt[h]=(v,prefix+[h])
        if not nxt:break
        front=nxt
    return dict(initial=t.state(),inverse=dict(ic),inverse_keys=len(rev),forward=dict(cnt),depths=depths,returns=list(returns.values()))

def inverse_coverage():
    # Use selected actual native edges from all inherited exact-cycle traces.
    entries=json.load(open('g094_general.json'))['cycle_entries'];c=Counter();rows=[]
    for i,e in enumerate(entries):
        u=fresh(e['entry']);start=canon(u);period=e.get('pairs')
        if period is None:
            print(e.keys());raise ValueError('trace key')
        for p in period:
            v=fork(u);r=v.rewrite(*p);assert freeports(v)==freeports(u)
            # Construct exact inverse only for this actual predecessor kind;
            # stop at first matching key, instead of enumerating unrelated predecessors.
            k=canon(u);found=None
            it=((a,b,'commutation') for a,b in inverse_comm(v)) if r=='gamma-delta' else ann_complete(v)
            for x,q,mode in it:
                if canon(x)!=k:continue
                w=fork(x);w.rewrite(*q);assert canon(w)==canon(v);found=mode;break
            assert found,(i,r,u.state(),v.state())
            c[found]+=1;rows.append(dict(entry=i,rule=r,mode=found));u=v
        assert canon(u)==start;c['periods']+=1
    return dict(counts=dict(c),rows=rows)

if __name__=='__main__':
    import sys
    lo=int(sys.argv[1]);hi=int(sys.argv[2]);out=[]
    for i,(g,s) in enumerate(targets()):
        if not lo<=i<hi:continue
        r=exact_join(s);r.update(index=i,group=g);out.append(r);print(i,g,r['inverse_keys'],r['forward'],[(x['length'],x['mode']) for x in r['returns']],flush=True)
    json.dump(out,open(f'g101_exact_{lo}_{hi}.json','w'),separators=(',',':'))
