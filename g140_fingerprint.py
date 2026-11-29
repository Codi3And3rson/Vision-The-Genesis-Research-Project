"""Phase-independent reachable population support functions, certified by integral transport."""
import json,itertools
from collections import Counter
import numpy as np
from scipy.optimize import linear_sum_assignment
import networkx as nx
from g135_identity import clone,canon
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g135_certify import instantiate
from g134_demo import mapped


def template(core):
    u=clone(core['initial']);v=clone(u);tr=list(map(tuple,core['trace']));states=[];kinds=[];maps={a:a for a in v.agents};births=[]
    for p in tr:
        states.append(clone(v));s,t=(v.agents[x] for x in p);kinds.append('mixed' if s!=t else s);n=v.next_id;v.rewrite(*p);births.append(list(range(n,v.next_id)))
    end={int(a):b for a,b in core['mapping'].items()};assert mapped(u,v,end);return states,tr,kinds,births,v,end


def rotations(core):
    states,tr,kinds,births,v,m=template(core);T=len(tr);nextstates=[];nexttr=[];nextmaps=[]
    for q,bs in zip(tr,births):
        nextstates.append(clone(v));nextmaps.append(dict(m));p=tuple(sorted(m[a] for a in q));nexttr.append(p);n=v.next_id;v.rewrite(*p)
        for a in q:del m[a]
        m.update(zip(bs,range(n,v.next_id)))
    for j,st in enumerate(states):
        trace=tr[j:]+nexttr[:j];mp=nextmaps[j];z=nextstates[j];assert mapped(st,z,mp)
        yield j,dict(initial=st.state(),trace=trace,mapping=mp),kinds[j:]+kinds[:j]


def support(g,w):
    n=len(w);assert sum(w)==0
    D=np.full((n,n),10**6,dtype=np.int64);np.fill_diagonal(D,0)
    for a,b,d in g.edges(data='lag'):D[a,b]=min(D[a,b],d)
    for k in range(n):D=np.minimum(D,D[:,k,None]+D[None,k,:])
    assert D.max()<10**6
    src=[i for i,x in enumerate(w) for _ in range(max(0,-x))];dst=[i for i,x in enumerate(w) for _ in range(max(0,x))];assert len(src)==len(dst)
    pairs=[]
    if src:
        a,b=linear_sum_assignment(D[np.ix_(src,dst)]);pairs=[(src[i],dst[j]) for i,j in zip(a,b)]
    cost=sum(int(D[a,b]) for a,b in pairs)
    es=list(g.edges(data='lag'))+[(b,a,-int(D[a,b])) for a,b in pairs];c=[0]*n
    for _ in range(n):
        for a,b,d in es:c[b]=min(c[b],c[a]+d)
    assert all(c[b]<=c[a]+d for a,b,d in es);c=[x-min(c) for x in c];assert sum(x*y for x,y in zip(w,c))==cost
    return dict(extra=cost,counts=c,matching=[[a,b,int(D[a,b]),f] for (a,b),f in sorted(Counter(pairs).items())])


def value(u,direction):
    return sum(direction[0] if s=='gamma' else direction[1] for s in u.agents.values())


def weights(kinds,d):return [sum(d) if k=='mixed' else -2*d[0] if k=='gamma' else -2*d[1] for k in kinds]

def run():
    from math import gcd
    directions=[(a,b) for a,b in itertools.product(range(-3,4),repeat=2) if gcd(a,b)==1];rows=[]
    for r in json.load(open('g136_cores.json'))['rows']:
        base=None;rot=[];attainments=[]
        for j,c,ks in rotations(r['core']):
            u=clone(c['initial']);g=phase_graph(fixed_transducer(u,c['trace'],c['mapping']));assert nx.is_strongly_connected(g);T=len(ks)
            if j==0:baseg=g;bk=ks
            else:
                # Shifting the reference cut changes the occurrence origin of wrapped phases only.
                ee={((a-j)%T,(b-j)%T):d+int(a<j)-int(b<j) for a,b,d in baseg.edges(data='lag')};assert ee=={(a,b):d for a,b,d in g.edges(data='lag')}
            vals=[]
            for d in directions:
                w=weights(ks,d);z=support(g,w);v=value(u,d)+z['extra'];vals.append(v)
                if j==0 or d in ((1,1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)):
                    y,seq=instantiate(c,z['counts']);assert value(y,d)==v;attainments.append(dict(phase=j,direction=d,maximum=v,certificate=z,sequence=seq,agents=len(y.agents)))
            if j==0:base=vals
            else:assert vals==base,(r['id'],j,vals,base)
            rot.append(dict(phase=j,population=len(u.agents),edges=g.number_of_edges(),support=vals))
        assert base[directions.index((1,1))]==r['maximum'] and -base[directions.index((-1,-1))]==r['minimum']
        rows.append(dict(parent=r['id'],directions=directions,support=base,rotations=rot,attainments=attainments));print(r['id'],len(rot),len(attainments),dict((str(d),base[directions.index(d)]) for d in ((1,1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1))),flush=True)
    return dict(rows=rows,distinct_fingerprints=len({tuple(r['support']) for r in rows}))
if __name__=='__main__':json.dump(run(),open('g140_fingerprint.json','w'),indent=2)
