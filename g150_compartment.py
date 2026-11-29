"""G150: causal compartment birth-flow census and boundary wire liveness.
Observer only; no changes to the kernel or inherited evidence.
"""
import json,collections,itertools
from pathlib import Path
import networkx as nx
from g122_lineage import get_trace,permanent,strip
from g123_routing import fixed_transducer
from g119_period import phase_graph,maximum_ideal
from g135_identity import clone
from g143_guard import components,wires
from g134_demo import reference
from g135_identity import State

def load(name):return json.loads(Path(name).read_text())
def census():
    for i,r in enumerate(load('g134_realize.json')['rows']):yield 'g134',str(i),r['witness']
    for r in load('g136_cores.json')['rows']:yield 'g136',r['id'],r['core']
    for i,r in enumerate(load('g147_recur.json')['rows']):yield 'g147',str(i),r['witness']
    for r in load('g148_cover.json')['representatives']:yield 'g148',r['id']+'-'+r['mode'],r['witness']
    for i,r in enumerate(load('g122_lineage.json')['rows']):yield 'g122',str(i),r
    for i,r in enumerate(load('g125_models.json')['rows']):yield 'g125',str(i),r['models'][0]['witness']
    yield 'g126','0',load('g126_witness.json')['rows'][0]['certificate']['witness']

def audit(w):
    u,v,ev,m=get_trace(w);p=permanent(u,v,m)
    if p:
        w=strip(w);u,v,ev,m=get_trace(w)
    assert not permanent(u,v,m)
    t=fixed_transducer(u,w['trace'],m);g=phase_graph(t);wg=t['weights'];gain,ideal=maximum_ideal(g,wg)
    cs=list(nx.strongly_connected_components(g));ci={j:i for i,c in enumerate(cs) for j in c};inv={b:a for a,b in m.items()};death={a:i for i,(pair,new) in enumerate(ev) for a in pair};flows=collections.Counter();lags=[];counts=collections.Counter();born=0
    for i,(pair,new) in enumerate(ev):
        for a in new:
            born+=1;cur=a;lag=0;seen=set()
            while cur not in death:
                assert cur in inv and cur not in seen;seen.add(cur);cur=inv[cur];lag+=1
            j=death[cur];assert g.has_edge(i,j) and g[i][j]['lag']<=lag
            flows[ci[i],ci[j]]+=1;lags.append(lag);counts[j]+=1
    assert born==2*len(ev) and all(counts[j]==2 for j in range(len(ev)))
    balances=[sum(wg[j] for j in c) for c in cs];cross=sum(n for (a,b),n in flows.items() if a!=b)
    for i,c in enumerate(cs):assert balances[i]==sum(n for (a,b),n in flows.items() if a==i and b!=i)-sum(n for (a,b),n in flows.items() if b==i and a!=i)
    cond=nx.condensation(g,cs);up=set();source_gain=[]
    for i in nx.topological_sort(cond):
        up.add(i);s=sum(balances[x] for x in up);assert s>=0 and s<=gain;source_gain.append(s)
    # Every wire that can reach a future principal is relevant. Boundary edges carry earlier tags forward.
    B=nx.DiGraph();B.add_nodes_from(range(len(t['wires'])));B.add_edges_from((-x-1,i) for i,z in enumerate(t['boundary']) for x in z if x<0)
    direct={-x-1 for z in t['parents'] for x in z if x<0};dist={a:0 for a in direct};q=collections.deque(direct)
    while q:
        b=q.popleft()
        for a in B.predecessors(b):
            if a not in dist:dist[a]=dist[b]+1;q.append(a)
    dead=set(B)-set(dist);edge_cross=sum(ci[a]!=ci[b] for a,b in g.edges())
    if gain==0:
        assert cross==0 and all(x==0 for x in balances)
        # Empirical stronger result for these exact periods, not assumed in the birth-flow proof.
        assert edge_cross==0
        if not dead and len(components(u))==1:assert len(cs)==1
    return dict(witness=w,removed_passive=len(p),agents=len(u.agents),closed=len(u.wires)==3*len(u.agents),components=len(components(u)),phases=len(ev),scc=len(cs),balances=balances,gain=gain,ideal=ideal,births=born,cross_births=cross,cross_causal_edges=edge_cross,topological_prefix_gains=source_gain,max_birth_lag=max(lags),wire_count=len(t['wires']),wire_dead=sorted(dead),wire_distance=[dist.get(i) for i in range(len(t['wires']))],wire_cycles=sum(len(c)>1 or any(B.has_edge(a,a) for a in c) for c in nx.strongly_connected_components(B)),wire_list=t['wires'])

def deletion_audit(r):
    """Delete each boundary wire separately; check first blocked reference event equals symbolic tag prediction."""
    w=r['witness'];root=clone(w['initial']);T=len(w['trace']);t=fixed_transducer(root,w['trace'],{int(a):b for a,b in w['mapping'].items()});periods=max([0]+[d for d in r['wire_distance'] if d is not None])+2
    ev,_=reference(dict(witness=w,initial_population=len(root.agents)),periods)
    tags=[1<<i for i in range(len(t['wires']))];first={};trace_count=0
    for k in range(periods):
        for j,ps in enumerate(t['parents']):
            mask=0
            for x in ps:
                if x<0:mask|=tags[-x-1]
            for i in range(len(tags)):
                if mask>>i&1:first.setdefault(i,(k,j))
        nxt=[]
        for z in t['boundary']:
            mask=0
            for x in z:
                if x<0:mask|=tags[-x-1]
            nxt.append(mask)
        tags=nxt
    assert set(first)==set(range(len(t['wires'])))-set(r['wire_dead'])
    outcomes=[]
    for i,(a,b) in enumerate(t['wires']):
        s=State(root);del s.u.wires[a],s.u.wires[b];s.u.validate();blocked=None
        for e,p in ev.items():
            q=s.active().get(frozenset(p))
            if q is None:blocked=e;break
            s.step(q,e);trace_count+=1
        assert blocked==first.get(i),(i,blocked,first.get(i))
        outcomes.append(dict(wire=i,blocked=blocked))
    return dict(cases=len(outcomes),steps=trace_count,outcomes=outcomes,periods=periods)

if __name__=='__main__':
    out=[]
    for group,id,w in census():
        r=audit(w);r.update(group=group,id=id);out.append(r)
    print('census',len(out),collections.Counter((r['gain']==0,r['components'],r['scc'],len(r['wire_dead'])>0) for r in out),flush=True)
    for r in out:
        if r['group'] in ('g136','g147','g148'):
            r['deletions']=deletion_audit(r);print('deletion',r['group'],r['id'],r['deletions']['cases'],flush=True)
    Path('g150_compartment.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n')
