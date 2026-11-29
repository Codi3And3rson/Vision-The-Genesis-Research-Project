"""Signed binary-port defects, exact local audit and three-agent obstruction.
All graph changes during proofs are native rewrites. Epsilon is excluded from
one-sided defect theorem; G103 polarized/normal-form results cover it separately.
"""
from g103_polarity import sign,polarized,all_small
from g103_equivalence import *
from g096_closure import enumerate_small
from pathlib import Path

def read(p):return json.loads(Path(p).read_text())
def write(p,r):Path(p).write_text(json.dumps(r,separators=(',',':'))+'\n')

def defect(u):
    if 'epsilon' in u.agents.values():raise ValueError('binary only')
    d=Counter();f=Counter();pop=Counter(u.agents.values())
    for p,q in edges(u):
        a,b=sign(u.agents[p[0]],p[1]),sign(u.agents[q[0]],q[1])
        if a==b:d[a]+=1
    for a,k in u.agents.items():
        for p in range(3):
            if (a,p) not in u.wires:f[sign(k,p)]+=1
    assert pop['delta']-pop['gamma']==2*(d[1]-d[-1])+f[1]-f[-1]
    return (d[1],d[-1]),(f[1],f[-1])

def one_sided(u):
    return 'epsilon' not in u.agents.values() and 0 in defect(u)[0]

def check_edge(u,p):
    d,f=defect(u);v=fork(u);rule=v.rewrite(*p);e,g=defect(v)
    delta=tuple(y-x for x,y in zip(d,e));df=tuple(y-x for x,y in zip(f,g))
    if rule=='gamma-delta':assert delta==(0,0) and df==(0,0)
    else:
        i=0 if rule=='gamma-gamma' else 1;j=1-i
        assert d[i]>=1 and delta[i]<=1 and delta[j]<=0
        assert 2*(delta[0]-delta[1])+df[0]-df[1]==(2 if i==0 else -2)
    if d[0]==0:assert e[0]==0
    if d[1]==0:assert e[1]==0
    if sum(f)==0:assert sum(g)==0
    return rule,delta,df

def local_audit():
    c=Counter();changes=Counter();checks=Counter()
    for pair in (('gamma','delta'),('gamma','gamma'),('delta','delta')):
        for n in range(3):
            for tail in product(('gamma','delta'),repeat=n):
                ks=pair+tail;ports=[(a,p) for a in range(1,len(ks)+1) for p in range(3) if (a,p) not in ((1,0),(2,0))]
                for es in matchings(ports,True):
                    u=Universe(capacity=32,fuel=32)
                    for k in ks:u.new_agent(k)
                    u.connect((1,0),(2,0))
                    for p,q in es:u.connect(p,q)
                    rule,delta,df=check_edge(u,(1,2));c[rule]+=1
                    changes[(rule,delta,df)]+=1
                    d,f=defect(u)
                    if 0 in d:checks['one_sided']+=1
                    if sum(f)==0:checks['closed']+=1
    return dict(rules=dict(c),checks=dict(checks),changes=[dict(rule=r,defect_delta=d,free_delta=f,count=n) for (r,d,f),n in sorted(changes.items())])

def resolve3():
    rows=[]
    for r in read('g103_small3.json'):
        u=fresh(r['initial']);path=list(r.get('pairs',[]));status=r['status']
        if status=='unresolved':
            path=[]
            if not one_sided(u):
                p=u.active_pairs()[0];assert {u.agents[a] for a in p}=={'gamma','delta'};u.rewrite(*p);path.append(p)
                p=next(p for p in u.active_pairs() if len({u.agents[a] for a in p})==1);u.rewrite(*p);path.append(p)
            assert one_sided(u);status='one_sided'
        else:
            for p in path:u.rewrite(*p)
            assert not u.active_pairs() if status=='terminal' else polarized(u)
        rows.append(dict(index=r['index'],initial=r['initial'],status=status,pairs=path,terminal=u.state(),defect=defect(u)[0] if 'epsilon' not in u.agents.values() else None))
    return rows

def components(u):
    unseen=set(u.agents);out=[]
    while unseen:
        _,order=rooted(u,min(unseen));ids=set(order);unseen-=ids
        v=Universe(capacity=32,fuel=32,agents={a:u.agents[a] for a in ids},next_id=u.next_id)
        for p,q in edges(u):
            if p[0] in ids:v.connect(p,q)
        out.append(v)
    return out

def complete_small3(rows):
    """All 3-agent graphs, including disconnected, no initial mixed pair.
    Reduce nonmixed steps until mixed available or terminal. Each mixed-active
    component then belongs to the already certified <=3 connected family."""
    table={canon(fresh(r['initial'])):r for r in rows};small2=read('g103_small2.json')['rows'];table.update({canon(fresh(r['initial'])):r for r in small2})
    counts=Counter();results=[]
    for u in all_small(3):
        s=u.state();path=[]
        while u.active_pairs() and not any({u.agents[a] for a in p}=={'gamma','delta'} for p in u.active_pairs()):
            p=u.active_pairs()[0];u.rewrite(*p);path.append(p)
        if not u.active_pairs():status='terminal';subs=[]
        else:
            subs=[]
            for v in components(u):
                k=canon(v)
                assert k in table,(v.state(),u.state())
                subs.append(table[k]['status'])
            status='component_obstruction'
        counts[status]+=1;results.append(dict(initial=s,pairs=path,terminal=u.state(),status=status,components=subs))
    return dict(counts=dict(counts),rows=results)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='local':
        r=local_audit();write('g104_local.json',r);print(r['rules'],r['checks'],len(r['changes']))
    else:
        r=resolve3();write('g104_small3.json',r);print(Counter(x['status'] for x in r),Counter(len(x['pairs']) for x in r if x['status']=='one_sided'))
        r=complete_small3(r);write('g104_all3.json',r);print(r['counts'],len(r['rows']))
