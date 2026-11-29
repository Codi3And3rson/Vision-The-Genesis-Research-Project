"""Independent saturation certificate and complete native symmetry audit."""
import json,random
from pathlib import Path
from collections import Counter
from g149_routing import native_graph,routing_graph,routes,provenance
from g148_cover import clone,comp,inv
from g064_recurrence import rooted
from g134_demo import mapped

def saturation(g,d):
    T=len(g);full=(1<<d)-1;L=max(z for a,b,z in g.edges(data='lag'));assert L>=1 and all(g.in_degree(j)>0 for j in g)
    masks=[];tail=0
    for k in range(64):
        row=[]
        for b in range(T):
            v=(1<<b) if k==0 and b<d else 0
            for a,_,l in g.in_edges(b,data='lag'):
                if l==0:assert a<b;v|=row[a]
                elif k>=l:v|=masks[k-l][a]
            row.append(v)
        masks.append(row);tail=tail+1 if all(v==full for v in row) else 0
        if tail>=L:return masks,L
    raise AssertionError('unresolved saturation')

def verify(r):
    g=native_graph(r);d=r['degree'];T=len(g);w=r['witness'];masks,L=saturation(g,d);raw,inf=provenance(w,d,len(masks));comparisons=extra=0
    for k,row in enumerate(masks):
        for j,v in enumerate(row):
            t=k*T+j;actual=inf[t]|(1<<j if k==0 and j<d else 0);assert v&actual==v;extra+=(actual!=v);comparisons+=1
    # Any later period remains full by induction over period and zero-lag phase order.
    assert all(v==(1<<d)-1 for row in masks[-L:] for v in row)
    u=clone(w['initial']);hist=Counter();roles=Counter();checks=0
    for i in range(0,T,d):
        base=min(u.agents);code,_=rooted(u,base);a=sum(rooted(u,x)[0]==code for x in u.agents);hist[a]+=1
        ps=w['trace'][i:i+d];assert all(tuple(p) in u.active_pairs() for p in ps);sig=[tuple(sorted(rooted(u,x)[0] for x in p)) for p in ps];roles[len(set(sig))]+=1
        for p in ps:u.rewrite(*p)
        checks+=1
    assert mapped(clone(w['initial']),u,{int(a):b for a,b in w['mapping'].items()})
    # Arbitrarily relabel local event-copy indices, conjugating the based return permutations.
    adj,omitted=routing_graph(g,d);rr=routes(adj,d);rng=random.Random(1492+T);gauge=0
    for _ in range(12):
        h={i:tuple(rng.sample(range(d),d)) for i in range(T//d)};z={a:[(b,l,comp(inv(h[b]),comp(p,h[a]))) for b,l,p in xs] for a,xs in adj.items()};ss=routes(z,d)
        before={comp(inv(h[0]),comp(tuple(x['permutation']),h[0])):(x['lag'],x['length']) for x in rr};after={tuple(x['permutation']):(x['lag'],x['length']) for x in ss};assert before==after;gauge+=1
    return dict(id=r['id'],mode=r['mode'],degree=d,period=T,saturation_periods=len(masks),max_dependency_lag=L,mask_checks=comparisons,additional_native_influences=extra,full_window_start=len(masks)-L,symmetry_frontiers=checks,automorphism_histogram=dict(hist),event_role_histogram=dict(roles),gauge_checks=gauge)
if __name__=='__main__':
    out=[]
    for r in json.loads(Path('g148_cover.json').read_text())['representatives']:
        z=verify(r);out.append(z);print(z,flush=True);Path('g149_verify.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n')
