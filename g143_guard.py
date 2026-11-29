"""Preconnected native guard: exact projection through active and native-born interfaces.
No observer acts on the live graph after initialization except selecting legal native rewrites.
"""
from genesis_kernel import Universe
import json,random,itertools
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def clone(u):return Universe.from_state(u.state() if isinstance(u,Universe) else u)
def wires(u):return sorted((a,b) for a,b in u.wires.items() if a<b)
def cut(u,a,b):assert u.wires[a]==b and u.wires[b]==a;del u.wires[a],u.wires[b]
def same(a,b):return a.agents==b.agents and a.wires==b.wires
def components(u):
    unseen=set(u.agents);cs=[]
    while unseen:
        s={unseen.pop()};todo=list(s)
        while todo:
            x=todo.pop()
            for i in range(3 if u.agents[x]!='epsilon' else 1):
                z=u.wires.get((x,i))
                if z and z[0] in unseen:unseen.remove(z[0]);s.add(z[0]);todo.append(z[0])
        cs.append(s)
    return cs

def product(a,b):
    u=Universe(capacity=2048,fuel=1000000);groups=[]
    for v in (a,b):
        m={x:u.new_agent(s) for x,s in sorted(v.agents.items())};groups.append(set(m.values()))
        for (x,i),(y,j) in wires(v):u.connect((m[x],i),(m[y],j))
    return u,groups

def insert(u,w1,w2,kind):
    """Replace two wires by a guard. Direct delta/gamma or four-agent latent source."""
    a,c=w1;b,d=w2;cut(u,a,c);cut(u,b,d)
    sp='gamma' if kind.endswith('gamma') else 'delta';latent=kind.startswith('latent')
    if sp=='gamma':c,d=d,c # ensure crossed annihilation restores original wires
    if not latent:
        x,y=[u.new_agent(sp) for _ in range(2)];u.connect((x,0),(y,0))
        for p,e in zip(((x,1),(x,2),(y,1),(y,2)),(a,b,c,d)):u.connect(p,e)
        return dict(ids=[x,y],kind=kind,source=None)
    other='delta' if sp=='gamma' else 'gamma'
    A=u.new_agent(other);B=u.new_agent(sp);X=u.new_agent(other);Y=u.new_agent(other)
    u.connect((A,0),(B,0));u.connect((A,1),(A,2));u.connect((B,1),(X,0));u.connect((B,2),(Y,0))
    for p,e in zip(((X,1),(X,2),(Y,1),(Y,2)),(c,a,d,b)):u.connect(p,e)
    return dict(ids=[A,B,X,Y],kind=kind,source=[A,B])

def classify(u,ids):
    p=[];g=[]
    for q in u.active_pairs():
        k=sum(x in ids for x in q);assert k!=1,('cross-active pair',q)
        (g if k==2 else p).append(q)
    return p,g

def discharge(u,ids):
    v=clone(u);ids=set(ids);steps=0;peak=len(v.agents)
    while ids:
        _,g=classify(v,ids);assert g,('blocked guard',ids)
        q=g[0];n=v.next_id;v.rewrite(*q);ids.difference_update(q);ids.update(range(n,v.next_id));steps+=1;peak=max(peak,len(v.agents));assert steps<=100
    return v,steps,peak

def verify_root(root,ref,ids):
    v,n,pk=discharge(root,ids);assert same(v,ref);return n,pk

def local_orders(root,ref,ids):
    """Exhaustive guard-only orders; compare by actual surviving endpoint IDs."""
    count=0;term=0;stats=Counter()
    def walk(u,gids):
        nonlocal count,term
        count+=1
        if not gids:
            assert same(u,ref);term+=1;return
        _,g=classify(u,gids);assert g
        for q in g:
            v=clone(u);n=v.next_id;r=v.rewrite(*q);stats[r]+=1;walk(v,(gids-set(q))|set(range(n,v.next_id)))
    walk(root,set(ids));return dict(nodes=count,orders=term,rules=dict(stats))

KINDS=('direct_delta','direct_gamma','latent_delta','latent_gamma')
def run_trial(ref,edges,kind,seed,delay=96,steps=96):
    rng=random.Random(seed);u=clone(ref);g=insert(u,*edges,kind);ids=set(g['ids']);root=u.state();bound_extra=6 if kind.startswith('latent') else 2
    initial_projection=verify_root(u,ref,ids);initial_components=len(components(u));assert initial_components==1
    stats=Counter();peak=len(u.agents);guard_peak=len(ids);trace=[];transport=[];project=clone(ref);product_peak=len(project.agents)
    for j in range(delay+steps+8):
        ps,gs=classify(u,ids);assert ps or gs
        # Delay guard activation while parent can proceed; then interleave fairly, forcing completion after delay+16.
        opts=ps if j<delay and ps else (gs if ids and j>=delay+16 else ps+gs)
        q=rng.choice(opts);is_guard=q in gs
        old_links={(p,b) for p,b in u.wires.items() if p[0] in ids and b[0] not in ids}
        touched=any(b[0] in q for p,b in old_links)
        n=u.next_id;rule=u.rewrite(*q);trace.append(q);stats[rule]+=1
        if is_guard:
            ids.difference_update(q);ids.update(range(n,u.next_id));stats['guard_steps']+=1
        else:
            assert q in project.active_pairs();project.next_id=n;assert project.rewrite(*q)==rule;stats['projected_steps']+=1
            if touched:
                stats['interface_touch_'+rule]+=1
                new_links={(p,b) for p,b in u.wires.items() if p[0] in ids and b[0] not in ids}
                if old_links!=new_links:stats['boundary_changes']+=1
                if len(transport)<3:transport.append(dict(step=j,rule=rule,pair=q,before=sorted(old_links),after=sorted(new_links)))
        v,nleft,_=discharge(u,ids);assert same(v,project);assert len(u.agents)==len(project.agents)+len(ids);assert len(ids)<=bound_extra
        stats['exact_projection_checks']+=1;peak=max(peak,len(u.agents));guard_peak=max(guard_peak,len(ids));product_peak=max(product_peak,len(project.agents))
        if not ids and j>=delay+steps-1:break
    assert not ids and same(u,project);assert len(components(u))>=2
    return dict(kind=kind,seed=seed,delay=delay,root=root,projection_initial=ref.state(),edges=edges,guard=g,trace=trace,stats=dict(stats),initial_components=initial_components,peak=peak,guard_peak=guard_peak,product_peak=product_peak,transport=transport,output=u.state(),initial_discharge=initial_projection)

def main():
    cores=json.loads((ROOT/'g136_cores.json').read_text())['rows'];rng=random.Random(143001);counts=Counter();rows=[];local=[];examples=[]
    # Exhaust every cross-core wire pair at the five minimum representatives, all 15 unordered core pairs and four guard forms.
    for i,a in enumerate(cores):
        for b in cores[i:]:
            ref,groups=product(clone(a['min_state']),clone(b['min_state']));wa,wb=[[w for w in wires(ref) if w[0][0] in grp] for grp in groups]
            for w1,w2 in itertools.product(wa,wb):
                for kind in KINDS:
                    v=clone(ref);g=insert(v,w1,w2,kind);v.validate();n,pk=verify_root(v,ref,g['ids']);assert n==(4 if kind.startswith('latent') else 1);counts[kind]+=1
            for kind in KINDS:
                w1,w2=rng.choice(wa),rng.choice(wb);v=clone(ref);g=insert(v,w1,w2,kind);r=local_orders(v,ref,g['ids']);local.append(dict(pair=[a['id'],b['id']],kind=kind,**r))
            # 8 stress configurations per pair, chosen without future event info; start at independent random frontiers.
            for j in range(8):
                x,y=clone(a['min_state']),clone(b['min_state'])
                for v in (x,y):
                    for _ in range(rng.randrange(0,97)):v.rewrite(*rng.choice(v.active_pairs()))
                ref,groups=product(x,y);wa,wb=[[w for w in wires(ref) if w[0][0] in grp] for grp in groups];kind=KINDS[j%4];r=run_trial(ref,(rng.choice(wa),rng.choice(wb)),kind,rng.randrange(2**32),delay=(0,32,96,192)[j%4],steps=96)
                r['pair']=[a['id'],b['id']];r['bound']=a['maximum']+b['maximum']+(6 if kind.startswith('latent') else 2);assert r['peak']<=r['bound'];rows.append(r)
            print(a['id'],b['id'],'local placements',sum(counts.values()),'trials',len(rows),flush=True)
    # Independent event-local coverage: find stress examples touching each binary rule.
    for rule in ('gamma-delta','gamma-gamma','delta-delta'):
        candidates=[(i,r) for i,r in enumerate(rows) if r['stats'].get('interface_touch_'+rule)]
        assert candidates;examples.append(dict(rule=rule,trial=candidates[0][0],touched=candidates[0][1]['stats']['interface_touch_'+rule]))
    stats=Counter();
    for r in rows:stats.update(r['stats'])
    z=dict(placements=dict(counts),local=local,trial_count=len(rows),stats=dict(stats),examples=examples,rows=rows)
    (ROOT/'g143_guard.json').write_text(json.dumps(z,indent=2));print('TOTAL',dict(counts),dict(stats),flush=True)
if __name__=='__main__':main()
