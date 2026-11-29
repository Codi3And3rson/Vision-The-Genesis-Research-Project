"""Deterministic resource-selection experiments; no runtime host graph edits."""
import json
from pathlib import Path
from itertools import product
from g090_selection import *
from g090_dock import audit_probes,P,build_probes
from g090_retention import audit_retention
ROOT=Path(__file__).resolve().parent
@lru_cache(None)
def trees(n):
    if not n:return (F,)
    return ((E,) if n==1 else ()) + tuple(G(t,s) for t in trees(n-1) for s in (1,2)) + tuple(D(l,r) for i in range(n) for l in trees(i) for r in trees(n-1-i))
def random_tree(n,r):
    if not n:return F
    kind=r.choice(('D','G','E') if n==1 else ('D','D','G'))
    if kind=='E':return E
    if kind=='G':return G(random_tree(n-1,r),r.choice((1,2)))
    i=r.randrange(n);return D(random_tree(i,r),random_tree(n-1-i,r))
def corridor(n,r):
    t=F
    for i in range(n):
        shield=G(random_tree(r.randint(1,5),r),r.choice((1,2)))
        t=D(shield,t) if r.randrange(2) else D(t,shield)
    return t

def check(a,field='orders'):
    assert a[field]>0 and not a.get('bounded') and not a.get('rejected') and not a.get('unsafe') and not a.get('wrong'),a
    return a

def experiment():
    exhaustive=[];r=Random(9001)
    for n in range(1,5):
        for t in trees(n):
            a=check(audit(t));a['poset_orders']=count_orders(prediction(t)[0]);assert a['orders']==a['poset_orders'];exhaustive.append(a)
    print('exhaustive',len(exhaustive),flush=True)
    # All four symbol choices at identical branch-tag wiring; payloads unchanged.
    paired=[]
    for i in range(24):
        p,q=[random_tree(r.randint(1,3),r) for _ in range(2)];row=[];reference=None
        for x,y in product(('gamma','delta'),repeat=2):
            t=D(G(p) if x=='gamma' else D(p,F),G(q) if y=='gamma' else D(q,F))
            u,_,_=build(t);wires=u.state()['wires'];reference=wires if reference is None else reference;assert reference==wires
            a=check(audit(t));a['tags']=[x,y];a['poset_orders']=count_orders(prediction(t)[0]);assert a['orders']==a['poset_orders'];row.append(a)
        paired.append(row)
    print('paired',len(paired)*4,flush=True)
    # Exhaustive small serial chains; larger chains sampled at three schedule policies.
    serial=[]
    for n in range(1,7):
        t=corridor(n,r);a=check(audit(t));assert a['survivors']==1 and a['protected_branches']==n and a['used']==2*n and a['rewrites']==3*n;a['poset_orders']=count_orders(prediction(t)[0]);assert a['orders']==a['poset_orders'];serial.append(a)
    large=[]
    for n in (8,16,32,64,128):
        t=corridor(n,r);runs=[run(t,seed=9002+i,mode=m,trace=(n==8 and i==0)) for i,m in enumerate(['cleanup_first','cleanup_last']+['random']*8)]
        assert all(x['survivors']==1 and x['protected_branches']==n and x['used']==2*n and x['rewrites']==3*n for x in runs);large.append(dict(n=n,tree=t,runs=runs))
    print('serial',len(serial),len(large)*10,flush=True)
    # Identical probe modules on both branches. A tag changes only the symbol.
    probe_rows=[];control_rows=[]
    payloads=[P,D(P,F),D(F,P),D(P,E),D(G(P),P),D(P,G(P,2))]
    for i,p in enumerate(payloads):
        q=payloads[(i+1)%len(payloads)]
        reference=None
        for x,y in product(('gamma','delta'),repeat=2):
            t=D(G(p) if x=='gamma' else D(p,F),G(q) if y=='gamma' else D(q,F))
            u,*_=build_probes(t);wires=u.state()['wires'];reference=wires if reference is None else reference;assert reference==wires
            a=check(audit_probes(t,trace=(i==0)));assert a['orders']==a['poset_orders'];a['tags']=[x,y];probe_rows.append(a)
            if a['active_docks']:
                c=audit_probes(t,control='bypass');assert c['unsafe']>0 and not c['orders'] and not c['bounded'];control_rows.append(c)
    print('probes',len(probe_rows),len(control_rows),flush=True)
    # Preserve an unused subtree attached to a surviving native loop via passive junction.
    retention=[]
    for i,p in enumerate(tuple(x for n in range(1,4) for x in trees(n))):
        for tag in ('gamma','delta'):
            a=check(audit_retention(p,tag,trace=i==0 or p==D()));retention.append(a)
    print('retention',len(retention),flush=True)
    sample=D(G(D(D(),E)),D(F,F));lit=check(audit(sample,literal=True));assert lit['orders']==audit(sample)['orders']
    samplep=D(G(P),D(P,F));litp=check(audit_probes(samplep,literal=True));assert litp['orders']==audit_probes(samplep)['orders']
    from g086_cleanup import audit as service
    inherited=[]
    for n in (1,2,4,8,16):
        a=service(n);inherited.append({k:v for k,v in a.items() if k not in ('initial','examples','roles','trace','terminal','records')})
    return dict(objective='G-090',exhaustive=exhaustive,paired=paired,serial=serial,large=large,probes=probe_rows,controls=control_rows,retention=retention,literal=[lit,litp],inherited_service=inherited,runtime_host_graph_edits=0)
def summary(d):
    for k,v in [('exhaustive',d['exhaustive']),('paired',[a for row in d['paired'] for a in row]),('serial',d['serial']),('probes',d['probes']),('retention',d['retention'])]:
        print(k,len(v),'states',sum(a['states'] for a in v),'orders',sum(a['orders'] for a in v),'protected_agents',sum(a['protected_agents'] for a in v),'active_docks',sum(a.get('active_docks',0) for a in v),'hidden_docks',sum(a.get('hidden_docks',0) for a in v))
    print('large',[(a['n'],a['runs'][0]['protected_agents'],a['runs'][0]['rewrites'],a['runs'][0]['initial_agents'],a['runs'][0]['final_agents'],a['runs'][0]['peak'],a['runs'][1]['peak']) for a in d['large']]);print('control unsafe',sum(a['unsafe'] for a in d['controls']));print('inherited',[(a.get('n'),a.get('counts'),a.get('states')) for a in d['inherited_service']])
if __name__=='__main__':
    d=experiment();(ROOT/'g090_results.json').write_text(json.dumps(d,indent=2)+'\n');summary(d)
