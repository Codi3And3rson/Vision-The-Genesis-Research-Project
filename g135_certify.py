"""Independent strand-edge reconstruction and exact extrema by subset-DP matching.
No dependency on the inherited min-cost-flow optimizer or event-count quotient.
"""
import json
from itertools import product
from functools import lru_cache
from g130_endpoints import audit,endpoint_graph
from g134_demo import reference
from genesis_kernel import Universe

def edges(spec):
    a=audit(spec);assert a['valid'];T,b,death,lag,*_=endpoint_graph(spec);e={}
    for p in a['principal_paths']:
        t,k=p['start_event'];assert p['phase_match'] and p['time_match'] and p['causal'] and p['birth_ok']
        ps=[(b[tuple(x[:2])],k-l) for x,l in p['path']]+[(j,k-l) for j,l in p['splices']]+[(b[tuple(x)],lag[tuple(x)]) for x in [p['start_child'],p['end_child']]]
        for x,d in ps:assert d>=0; e[x,t]=min(e.get((x,t),d),d)
    return e

def extremum(e,w):
    n=len(w);inf=10**6;D=[[0 if i==j else e.get((i,j),inf) for j in range(n)] for i in range(n)]
    for k,i,j in product(range(n),repeat=3):D[i][j]=min(D[i][j],D[i][k]+D[k][j])
    assert max(map(max,D))<inf
    src=[i for i,x in enumerate(w) if x<0];dst=[i for i,x in enumerate(w) if x>0];assert len(src)==len(dst) and set(map(abs,w))=={2}
    @lru_cache(None)
    def match(mask):
        k=mask.bit_count()
        if k==len(src):return 0,()
        return min((D[src[k]][j]+match(mask|1<<q)[0],(j,)+match(mask|1<<q)[1]) for q,j in enumerate(dst) if not mask>>q&1)
    cost,order=match(0);pairs=list(zip(src,order));constraints=[(a,b,d) for (a,b),d in e.items()]+[(b,a,-D[a][b]) for a,b in pairs];c=[0]*n
    for _ in range(n):
        for a,b,d in constraints:c[b]=min(c[b],c[a]+d)
    assert all(c[b]<=c[a]+d for a,b,d in constraints);c=[v-min(c) for v in c];assert sum(x*y for x,y in zip(c,w))==2*cost
    return dict(extra=2*cost,counts=c,matching=[[a,b,D[a][b]] for a,b in pairs],dp_states=match.cache_info().currsize)

def instantiate(witness,counts):
    T=len(counts);s={'witness':witness,'initial_population':len(witness['initial']['agents'])};events,_=reference(s,max(counts)+1);u=Universe.from_state(witness['initial']);live={('initial',a):a for a in u.agents};seq=[]
    for (k,j),(a,b) in events.items():
        if k>=counts[j]:continue
        x,y=live.pop(a),live.pop(b);assert tuple(sorted((x,y))) in u.active_pairs();n=u.next_id;u.rewrite(*sorted((x,y)))
        for i,v in enumerate(range(n,u.next_id)):live['birth',k,j,i]=v
        seq.append([k,j])
    return u,seq

def run():
    rows=[]
    for r in json.load(open('g134_realize.json'))['rows']:
        e=edges(r['spec']);assert e=={(a,b):d for a,b,d in r['phase_edges']};w=[2 if x=='M' else -2 for x in r['spec']['order']];hi=extremum(e,w);lo=extremum(e,[-x for x in w]);assert hi['extra']==r['bound']['extra'];u,seq=instantiate(r['witness'],hi['counts']);v,seq2=instantiate(r['witness'],lo['counts']);assert len(u.agents)==r['initial']+hi['extra'] and len(v.agents)==r['initial']-lo['extra'];rows.append(dict(index=r['index'],initial=r['initial'],maximum=len(u.agents),minimum=len(v.agents),max_certificate=hi,min_certificate=lo,max_sequence=seq,min_sequence=seq2,min_state=v.state(),edges=len(e)));print(r['index'],r['initial'],len(v.agents),len(u.agents),flush=True)
    return rows
if __name__=='__main__':json.dump({'rows':run()},open('g135_extrema.json','w'))
