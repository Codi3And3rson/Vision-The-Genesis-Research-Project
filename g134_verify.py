"""Independent native validation of finite count bounds and compact-entry lemma."""
from g134_realize import *
from g133_components import analyze
from g119_period import all_ideals,maximum_ideal
from g118_fair import Run
from g132_check import normalize
from g134_solver import query
from g110_weighted import quotient
from collections import Counter

def reduced(s,z):
    o=s['order'];P={i for i,k in enumerate(o) if k=='M'};A=set(range(len(o)))-P;E=set(z['entries']);g=nx.DiGraph();g.add_nodes_from(range(len(o)));g.add_edges_from(z['edges']);_,birth,death,*_=endpoint_graph(s);b=nx.DiGraph();b.add_nodes_from(g);b.add_edges_from((birth[x],death[x]) for x in birth)
    assert set(b.edges)<=set(g.edges)
    assert all(nx.descendants(b,v)&A for v in P)
    # Any strand edge stays inside one undirected birth component.
    bc={v:i for i,c in enumerate(nx.weakly_connected_components(b)) for v in c};assert all(bc[u]==bc[v] for u,v in g.edges)
    strong=nx.is_strongly_connected(g);mutual=bool(E) and all(nx.has_path(g,a,b) for a in E for b in E)
    pred=z['covered_creation']==len(P) and z['covered_ann']==len(A) and mutual
    assert strong==pred
    return dict(strong=strong,mutual=mutual,blocks=len(set(bc.values())),birth_edges=len(b.edges),causal_edges=len(g.edges))

def native(r,seed):
    c=r['witness'];u=clone(c['initial']);t=fixed_transducer(u,c['trace'],{int(a):b for a,b in c['mapping'].items()});g=phase_graph(t);w=t['weights'];N=len(w);bound=exact(g,w);assert bound==r['bound'];assert maximum_ideal(g,w)[0]==0;assert all_ideals(g,w)==[(0,[]),(0,list(range(N)))];assert not mixed_cycle(u)
    # A count vector is an ideal iff all lag inequalities hold. Execute its actual events.
    counts=bound['counts'];periods=max(max(counts)+1,48);causal,tokens,reference,parents=instantiate(u,c['trace'],t,periods)
    assert not mixed_cycle(causal.u)
    v=Run(u,tokens);done=set();seq=[];peak=len(u.agents)
    for e,ev in enumerate(reference.events):
        if e//N>=counts[e%N]:continue
        assert set(parents[e])<=done and ready(v,ev);v.execute(ev);done.add(e);seq.append([e//N,e%N]);peak=max(peak,len(v.u.agents));assert not mixed_cycle(v.u)
    assert len(v.u.agents)==len(u.agents)+bound['extra'] and peak==len(v.u.agents)
    assert not passive(v.u)[0]
    # Independently inspect all native active pairs, not just selected events.
    attained=v.u.state()
    rng=random.Random(seed);stats=Counter();maxpop=0;examples=[]
    event_index={ev:i for i,ev in enumerate(reference.events)}
    children=[[] for _ in parents]
    for e,ps in enumerate(parents):
        for p in ps:children[p].append(e)
    for policy in ('random','creation_first','annihilation_first','delay_phase0'):
        v=Run(u,tokens);cnt=[0]*N;done=set();pk=len(u.agents)
        missing=list(map(len,parents));front={e for e,d in enumerate(missing) if d==0};next_phase=[0]*N
        for step in range(384):
            actual={tuple(sorted(v.ids[a] for a in p)) for p in v.u.active_pairs()};assert actual<=event_index.keys()
            actuale={event_index[e] for e in actual};assert actuale==front and front,(actuale,front)
            stats['frontier_comparisons']+=1;stats['enabled_options']+=len(front)
            if policy=='random':e=rng.choice(sorted(front))
            elif policy=='creation_first':e=min(sorted(front),key=lambda e:(-w[e%N],rng.random()))
            elif policy=='annihilation_first':e=min(sorted(front),key=lambda e:(w[e%N],rng.random()))
            else:e=min(sorted(front),key=lambda e:(e%N==0,rng.random()))
            j=e%N;stats['out_of_phase_order']+=e//N!=next_phase[j]
            assert set(parents[e])<=done;v.execute(reference.events[e]);done.add(e);cnt[j]+=1;front.remove(e)
            while next_phase[j]*N+j in done:next_phase[j]+=1
            for f in children[e]:
                missing[f]-=1
                if missing[f]==0:front.add(f)
            pk=max(pk,len(v.u.agents));assert len(v.u.agents)==len(u.agents)+sum(a*b for a,b in zip(cnt,w));assert len(v.u.agents)<=len(u.agents)+bound['extra'];assert all(cnt[b]<=cnt[a]+d['lag'] for a,b,d in g.edges(data=True));assert not mixed_cycle(v.u) and not passive(v.u)[0]
        examples.append(dict(policy=policy,steps=384,peak=pk,counts=cnt));maxpop=max(maxpop,pk)
    return dict(index=r['index'],initial=len(u.agents),bound=len(u.agents)+bound['extra'],attained_peak=peak,attainment_steps=len(seq),attainment_sequence=seq,attainment_state=attained,stats=dict(stats),policies=examples,max_policy_peak=maxpop,phase_edges=len(g.edges),certificate=bound,entry_reduction=reduced(r['spec'],shape(r['spec'])))

def experiment():
    stats=Counter();controls=[];r0=read('g134_realize.json')['rows'];rr=read('g133_components.json')['rows']
    for r in rr:
        z=reduced(r['spec'],r['result']);stats['endpoint_controls']+=1;stats['birth_edges']+=z['birth_edges'];stats['causal_edges']+=z['causal_edges'];stats['strong_controls']+=z['strong']
    # Independent pinned controls: balanced candidate and known unbalanced shape.
    for r in [r0[0],next(x for x in read('g133_native.json')['rows'] if 'witness' in x)]:
        s,z=normalize(grouped(r['witness']));M=s['order'].count('M');U=len(z['entries']);l=tuple(v for _,v in z['lengths']);p=query(M,U,l,'none',3000,pin=s);q=query(M,U,l,'both',3000,pin=s,strong=True);assert p['status']=='sat' and q['status']==('sat' if z['gain']==0 else 'unsat');controls.append(dict(gain=z['gain'],pin=p['status'],strong=q['status']))
    rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(task,[(r,134100+i) for i,r in enumerate(r0)]):
            rows.append(r);print(r['index'],r['initial'],r['attained_peak'],r['stats'],flush=True);write('g134_verify.json',dict(stats=dict(stats),pins=controls,rows=rows))
    return dict(stats=dict(stats),pins=controls,rows=rows)
def task(x):return native(*x)
if __name__=='__main__':
    z=experiment();write('g134_verify.json',z)
