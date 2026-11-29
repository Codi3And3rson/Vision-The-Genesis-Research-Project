"""Complete connected retained-subgraph embedding at one to four cuts.
Missing ports must connect outside the donor, not to a wrong internal port.
"""
from g160_closure import *

def patterns(d):
    E=wires(d);ids=sorted(d.agents);index={a:i for i,a in enumerate(ids)};kinds=[d.agents[a] for a in ids];out=[]
    for k in range(1,5):
        for es in itertools.combinations(E,k):
            v=clone(d)
            for e in es:cut(v,*e)
            if len(components(v))!=1:continue
            # fixed rare species anchor; favor retained active and internal adjacency.
            a=min(ids,key=lambda a:(kinds.count(d.agents[a]),-sum((a,i) in v.wires for i in range(3)),a));order=[a];ix={a:0};checks=[]
            for x in order:
                for i in range(3):
                    p=v.wires.get((x,i))
                    if p is None:continue
                    y,j=p
                    if y not in ix:ix[y]=len(order);order.append(y);checks.append((ix[x],i,ix[y],j,d.agents[y],True))
                    elif ix[x]<ix[y] or x==y and i<j:checks.append((ix[x],i,ix[y],j,d.agents[y],False))
            assert len(order)==12
            out.append((k,tuple(order),tuple(checks),tuple((ix[a],i) for e in es for a,i in e),es,d.agents[a]))
    return out

def scan(u,ps):
    hits=[];counts=collections.Counter();by={s:[a for a,t in u.agents.items() if t==s] for s in ('gamma','delta')};w=u.wires;ag=u.agents
    for k,order,checks,missing,es,sp in ps:
        for a in by[sp]:
            counts[k]+=1;mp=[a];seen={a};ok=True
            for x,i,y,j,t,new in checks:
                e=w.get((mp[x],i))
                if e is None or e[1]!=j:ok=False;break
                b=e[0]
                if new:
                    if b in seen or ag[b]!=t:ok=False;break
                    assert y==len(mp);mp.append(b);seen.add(b)
                elif b!=mp[y]:ok=False;break
            if ok and all(w.get((mp[x],i),(None,None))[0] not in seen and (mp[x],i) in w for x,i in missing):
                m=dict(zip(order,mp));hits.append(dict(cuts=k,edges=es,mapping=m));
    return hits,dict(counts)

def run():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);ps=patterns(d);stats=collections.Counter();by=collections.Counter(p[0] for p in ps);rows=[];pos=[]
    for i,r in enumerate(load('g159_ledger_controls.json')['rows']):
        u=clone(r['bypass_final']);hits,c=scan(u,ps);stats.update(c);rows.append(dict(i=i,group=r['group'],id=r['id'],hits=hits,checks=c))
    print('growth',dict(stats),'hits',sum(len(r['hits']) for r in rows),flush=True)
    for i,r in enumerate(load('g160_closure.json')['rows']):
        u=sub(clone(r['final']),set(clone(r['final']).agents)-set(r['old_donor_ids']));hits,c=scan(u,ps);mp={int(a):b for a,b in r['fresh_mapping'].items()};assert any(h['cuts']==r['cuts'] and h['mapping']==mp for h in hits);pos.append(dict(i=i,hits=len(hits),checks=c))
    print('positive',len(pos),'hits',sum(r['hits'] for r in pos),flush=True)
    z=dict(pattern_counts=dict(by),growth_checks=dict(stats),growth=rows,positive=pos);save('g160_embed.json',z);return z
if __name__=='__main__':run()
