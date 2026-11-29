"""Independent boundary-strand projection and simultaneous preconnected guards."""
from g143_guard import *

def boundary_projection(u,modules):
    # No native rewrite used: trace virtual pairings of all surviving guard boundaries.
    ids=set().union(*(m['live'] for m in modules));links=[];boundary=set();covered=set()
    for m in modules:
        live=m['live'];src=m['source'];assert not covered&live;covered|=live
        if not live:continue
        if src and set(src)<=live:
            _,_,x,y=m['ids'];assert live==set(m['ids']);p=[(x,1),(x,2),(y,1),(y,2)]
            pairs=((0,1),(2,3)) if m['kind'].endswith('delta') else ((1,2),(0,3))
            links.extend((p[i],p[j]) for i,j in pairs);boundary.update(p)
        else:
            ps=[q for q in u.active_pairs() if set(q)<=live];assert set().union(*(set(q) for q in ps))==live
            for a,b in ps:
                sp=u.agents[a];assert sp==u.agents[b] and sp in ('gamma','delta')
                for i in (1,2):
                    p,q=(a,i),(b,3-i if sp=='gamma' else i);links.append((p,q));boundary.update((p,q))
    external={(a,i) for a,s in u.agents.items() if a not in ids for i in range(1 if s=='epsilon' else 3)};allowed=boundary|external
    links.extend((a,b) for a,b in wires(u) if a in allowed and b in allowed)
    assert all(b in allowed for a,b in u.wires.items() if a in allowed)
    adj={p:[] for p in allowed}
    for a,b in links:adj[a].append(b);adj[b].append(a)
    v=Universe(capacity=u.capacity,fuel=u.fuel);v.agents={a:s for a,s in u.agents.items() if a not in ids};v.next_id=u.next_id
    unseen=set(allowed)
    while unseen:
        a=unseen.pop();todo=[a];ends=[]
        while todo:
            p=todo.pop()
            if p in external:ends.append(p)
            for q in adj[p]:
                if q in unseen:unseen.remove(q);todo.append(q)
        assert len(ends)<=2
        if len(ends)==2:v.connect(*ends)
    v.validate();return v

def module(m):return {**m,'live':set(m['ids'])}
def check_trace(r):
    u=clone(r['root']);ref=clone(r['projection_initial']);ms=[module(r['guard'])];stats=Counter();assert same(boundary_projection(u,ms),ref)
    for p in r['trace']:
        ids=set().union(*(m['live'] for m in ms));ps,gs=classify(u,ids);assert set(ps)<=set(ref.active_pairs());stats['enabled_options']+=len(ps);stats['guard_options']+=len(gs);p=tuple(p);n=u.next_id;rule=u.rewrite(*p)
        if p in gs:
            m=next(m for m in ms if set(p)<=m['live']);m['live'].difference_update(p);m['live'].update(range(n,u.next_id))
        else:ref.next_id=n;assert ref.rewrite(*p)==rule
        assert same(boundary_projection(u,ms),ref);stats['strand_checks']+=1
    assert same(u,clone(r['output']));return stats

def multi(a,b,seed,full,attainment):
    rng=random.Random(seed);ref,groups=product(clone(a['min_state']),clone(b['min_state']));u=clone(ref);wa,wb=[[w for w in wires(ref) if w[0][0] in g] for g in groups];rng.shuffle(wa);rng.shuffle(wb);k=min(len(wa),len(wb)) if full else 3;ms=[module(insert(u,x,y,KINDS[i%4])) for i,(x,y) in enumerate(zip(wa[:k],wb[:k]))];root=u.state();extra=sum(6 if m['source'] else 2 for m in ms);bound=a['maximum']+b['maximum']+extra;assert len(components(u))==1
    peak=len(u.agents);stats=Counter();seq=[];init_active=len(classify(u,set().union(*(m['live'] for m in ms)))[0]);assert same(boundary_projection(u,ms),ref)
    for t in range(512):
        ids=set().union(*(m['live'] for m in ms));ps,gs=classify(u,ids);assert set(ps)<=set(ref.active_pairs());stats['enabled_options']+=len(ps);stats['guard_options']+=len(gs)
        if not ids:break
        opts=ps if t<128 and ps else (gs if t>=256 else ps+gs);p=rng.choice(opts);n=u.next_id;rule=u.rewrite(*p);seq.append(p)
        if p in gs:
            m=next(m for m in ms if set(p)<=m['live']);m['live'].difference_update(p);m['live'].update(range(n,u.next_id));stats['guard_steps']+=1
        else:ref.next_id=n;assert ref.rewrite(*p)==rule;stats['native_steps']+=1
        assert same(boundary_projection(u,ms),ref);assert len(u.agents)==len(ref.agents)+sum(len(m['live']) for m in ms);assert len(u.agents)<=bound;stats['strand_checks']+=1;peak=max(peak,len(u.agents))
    assert not any(m['live'] for m in ms) and same(u,ref)
    # Restart and discharge every guard, then independently replay the saved exact product-maximum execution.
    v=clone(root);gids=set().union(*(set(m['ids']) for m in ms));v,ds,_=discharge(v,gids);old=clone(attainment['initial']);old.rewrite(*attainment['gate']);assert same(v,old);mapping={i:i for i in v.agents};path=[]
    for p in attainment['sequence']:
        q=tuple(sorted(mapping[x] for x in p));n=v.next_id;oldn=old.next_id;v.rewrite(*q);old.rewrite(*p);mapping.update(zip(range(oldn,old.next_id),range(n,v.next_id)));path.append(q)
    assert len(v.agents)==a['maximum']+b['maximum'];return dict(pair=[a['id'],b['id']],full=full,guards=k,initial_parent_active=init_active,root=root,sequence=seq,projection_peak=peak,root_bound=bound,extra=extra,product_maximum=len(v.agents),peak_attainment_steps=len(path),discharge_steps=ds,stats=dict(stats))

def wrap():
    # Transparent shields cannot repair a bad coupled net: discharge then replay the inherited growth certificate.
    a=json.load(open('g142_context.json'));b=json.load(open('g142_pair.json'));rows=[];rng=random.Random(143004)
    for r in [x for x in a['blind']+b['rows'] if x.get('classification',{}).get('status')=='growth']+b['realized']:
        base=clone(r['initial']);z=r.get('classification');bad=z is not None and z['status']=='growth';u=clone(base);edges=rng.sample(wires(u),2);m=insert(u,*edges,'latent_gamma');v,n,_=discharge(u,m['ids']);assert same(v,base);mp={i:i for i in base.agents};seq=(z['prefix']+z['pump'] if bad else r['sequence']);p0=None
        for j,p in enumerate(seq):
            if bad and j==len(z['prefix']):p0=len(v.agents)
            q=tuple(sorted(mp[x] for x in p));a0=base.next_id;b0=v.next_id;assert base.rewrite(*p)==v.rewrite(*q);mp.update(zip(range(a0,base.next_id),range(b0,v.next_id)))
        assert {mp[i]:s for i,s in base.agents.items()}==v.agents;assert {(mp[i],p):(mp[j],q) for (i,p),(j,q) in base.wires.items()}==v.wires
        if bad:assert len(v.agents)==p0+16
        else:assert len(components(v))==3
        rows.append(dict(parent=r['parent'],status='growth_preserved' if bad else 'readout_preserved',guard_discharge=n,continuation_steps=len(seq),population_increase=16 if bad else None,daughter_ceiling=None if bad else r['daughter_ceiling']))
    return rows

def main():
    rows=json.load(open('g143_guard.json'))['rows'];s=Counter()
    for r in rows:s.update(check_trace(r))
    print('independent',dict(s),flush=True)
    cs=json.load(open('g136_cores.json'))['rows'];ps=json.load(open('g136_product.json'))['rows'];multirows=[]
    for idx,(i,j) in enumerate(itertools.combinations_with_replacement(range(5),2)):
        for full in (False,True):multirows.append(multi(cs[i],cs[j],143020+2*idx+full,full,ps[idx]))
    ss=Counter()
    for r in multirows:ss.update(r['stats'])
    print('multi',len(multirows),dict(ss),flush=True);w=wrap();print('wrappers',Counter(r['status'] for r in w),flush=True)
    json.dump(dict(independent=dict(s),multi=multirows,multi_stats=dict(ss),wrappers=w),open('g143_multi.json','w'),indent=2)
if __name__=='__main__':main()
