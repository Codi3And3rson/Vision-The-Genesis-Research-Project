"""G-198: species-quota causal event frontiers (binary closed graphs).
Native kernel untouched. Causal tags and event quotas are observer-side only.
"""
from g197_research import *
from g165_causal import Tagged
RULES3=('gamma-delta','gamma-gamma','delta-delta')

def quotas(a,b,L):
    assert a[2]==b[2]==0
    g,d=b[0]-a[0],b[1]-a[1]
    return [(m,(m-g)//2,(m-d)//2) for m in range(max(0,g,d),L+1) if (m-g)%2==0 and (m-d)%2==0 and m+(m-g)//2+(m-d)//2<=L]

def kind(u,p):
    a,b=(u.agents[x] for x in p)
    return 0 if a!=b else 1 if a=='gamma' else 2

def counts(mask,rm):return tuple((mask&m).bit_count() for m in rm)
def fits(a,b):return all(x<=y for x,y in zip(a,b))

def frontier(A,q,cap=1200,popcap=1200):
    # All executed events have a transitive birth cone fitting q. An active
    # blocked event cannot be enabled in any history having that rule quota.
    reg={};u=Tagged(ready(A.state()),reg);birth={a:0 for a in u.u.agents};rm=[0,0,0];events=[];trace=[];deps=[];rounds=[];status='saturated'
    while True:
        ps=[]
        for p in u.u.active_pairs():
            dep=birth[p[0]]|birth[p[1]];k=kind(u.u,p);c=list(counts(dep,rm));c[k]+=1
            if fits(c,q):ps.append(p)
        if not ps:break
        if len(events)+len(ps)>cap or len(u.u.agents)+2*len(ps)>popcap:status='capped';break
        for p in ps:
            dep=birth.pop(p[0])|birth.pop(p[1]);k=kind(u.u,p);i=len(events);n=u.u.next_id;e=u.step(p);events.append(e);trace.append(list(p));deps.append(dep);rm[k]|=1<<i
            for a in range(n,u.u.next_id):birth[a]=dep|1<<i
        rounds.append(len(events))
    blocked=[]
    for p in u.u.active_pairs():
        dep=birth[p[0]]|birth[p[1]];k=kind(u.u,p);c=list(counts(dep,rm));c[k]+=1;blocked.append(dict(event=list(u.event(p)),counts=c,eligible=fits(c,q)))
    assert status!='saturated' or not any(x['eligible'] for x in blocked)
    return dict(quota=list(q),initial=ready(A.state()).state(),trace=trace,rounds=rounds,events=[list(e) for e in events],deps=[hex(x) for x in deps],rule_masks=[hex(x) for x in rm],final=u.u.state(),status=status,blocked=blocked,counts=list(counts((1<<len(events))-1,rm))),reg

def propagate(f):
    """Necessary selection of events from a saturated frontier. Birth cones
    are lower bounds on dependencies, not a claim of exact enabling DAG."""
    q=f['quota'];rm=list(map(lambda x:int(x,16),f['rule_masks']));deps=list(map(lambda x:int(x,16),f['deps']));avail=(1<<len(deps))-1;must=0;rounds=0
    while True:
        rounds+=1;old=(avail,must)
        if not fits(q,counts(avail,rm)) or not fits(counts(must,rm),q) or must&~avail:return dict(status='quota_impossible',rounds=rounds,available=list(counts(avail,rm)),mandatory=list(counts(must,rm)))
        for i,dep in enumerate(deps):
            bit=1<<i
            if avail&bit and (dep&~avail or not fits(counts(must|dep|bit,rm),q)):avail&=~bit
        for i,m in enumerate(rm):
            if (avail&m).bit_count()==q[i]:must|=avail&m
        for i,dep in reversed(list(enumerate(deps))):
            if must&(1<<i):must|=dep
        if old==(avail,must):return dict(status='open',rounds=rounds,available=list(counts(avail,rm)),mandatory=list(counts(must,rm)),available_mask=hex(avail),mandatory_mask=hex(must))

def exact_cut(f,reg,P,pr,cap=1200):
    """Exact native cuts using causal event sets, not schedule permutations."""
    assert f['status']=='saturated' and pr['status']=='open'
    q=f['quota'];rm=[int(x,16) for x in f['rule_masks']];deps=[int(x,16) for x in f['deps']];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);ix={tuple(e):i for i,e in enumerate(f['events'])};root=Tagged(Universe.from_state(f['initial']),reg);target=canon(P);st=Counter();seen={0};todo=deque([(root.u.state(),root.tags,0,[])]);hit=None
    while todo:
        s,tags,mask,trace=todo.popleft();u=Tagged(Universe.from_state(s),reg);u.tags=tags.copy();st['expanded']+=1
        if len(trace)==sum(q):
            assert counts(mask,rm)==tuple(q) and not must&~mask
            st['full_quota_cuts']+=1
            if canon(u.u)==target:hit=dict(trace=trace,final=u.u.state());break
            continue
        for p in u.u.active_pairs():
            e=u.event(p);i=ix.get(e)
            if i is None:continue
            bit=1<<i;new=mask|bit
            assert not mask&bit and not deps[i]&~mask
            if not av&bit or not fits(counts(new|must,rm),q):st['quota_pruned']+=1;continue
            if new in seen:st['duplicate_event_sets']+=1;continue
            if len(seen)>=cap:st['omitted']+=1;continue
            v=Tagged(Universe.from_state(s),reg);v.tags=tags.copy();assert v.step(p)==e;st['native_trials']+=1;seen.add(new);todo.append((v.u.state(),v.tags,new,trace+[list(p)]))
    return dict(status='hit' if hit else 'capped' if st['omitted'] else 'bounded_negative',states=len(seen),stats=dict(st),hit=hit)

def solve(A,P,L,frontcap=1200,popcap=1200,cutcap=1200):
    rows=[]
    for q in quotas(species(A),species(P),L):
        f,reg=frontier(A,q,frontcap,popcap);pr=None;x=None
        if f['status']=='saturated':
            pr=propagate(f)
            if pr['status']=='open':x=exact_cut(f,reg,P,pr,cutcap)
        status='capped' if f['status']=='capped' else 'bounded_negative' if pr['status']=='quota_impossible' else x['status']
        rows.append(dict(frontier=f,propagation=pr,cut=x,status=status))
    return rows

def run():
    z=read('g197_evidence.json')['rows'];out=[]
    for r in z:
        c=r['case'];A,P=ready(c['A']),ready(c['parent']);rows=solve(A,P,24,900,1200,900)
        out.append(dict(profile=c['profile'],branch=c['branch'],rows=rows));print(c['profile'],c['branch'],Counter(x['status'] for x in rows),[(x['frontier']['counts'],x['propagation'] and x['propagation']['status'],x['cut'] and x['cut']['states']) for x in rows],flush=True)
        open('g198_recovery.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
if __name__=='__main__':run()
