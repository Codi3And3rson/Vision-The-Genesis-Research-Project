"""Periodic causal transducer: exact one-period symbolic wire substitutions."""
from g119_causal import *
from itertools import combinations
from collections import deque
class Raw(Causal):
    def reduce(self,s):return frozenset(s)

def transducer(u,trace):
    c=Raw(u);wires=sorted(c.labels);c.labels={w:frozenset({-i-1}) for i,w in enumerate(wires)};weights=[];start_pairs=set(u.active_pairs());used=set()
    for p in trace:
        p=tuple(sorted(p));weights.append(2 if c.u.agents[p[0]]!=c.u.agents[p[1]] else -2);c.step(p);used.add(p)
    m=correspondence(u,c.u);assert m is not None and verify_mapping(u,c.u,m)
    assert start_pairs<=used and sum(weights)==0
    boundary=[sorted(c.labels[edge((m[a],i),(m[b],j))]) for (a,i),(b,j) in wires]
    return dict(wires=wires,parents=[sorted(s) for s in c.parents],boundary=boundary,weights=weights,mapping=m)

def phase_graph(t):
    # From each event phase, follow references to previous period wire tags.
    # The first visit to a wire has the smallest possible period delay.
    m=len(t['weights']);g=nx.DiGraph();g.add_nodes_from(range(m));delays={}
    for i,ps in enumerate(t['parents']):
        q=deque((x,0) for x in ps);seen=set()
        while q:
            x,d=q.popleft()
            if x>=0:
                if (x,i) not in delays or d<delays[x,i]:delays[x,i]=d
            elif x not in seen:
                seen.add(x);q.extend((y,d+1) for y in t['boundary'][-x-1])
    for (a,b),d in delays.items():g.add_edge(a,b,lag=d)
    assert all(d or a<b for (a,b),d in delays.items())
    return g

def all_ideals(g,weights):
    # Only used on small period phase graphs, not the original batch subsets.
    scc=list(nx.strongly_connected_components(g));out=[]
    for n in range(len(scc)+1):
        for c in combinations(scc,n):
            s=set().union(*c)
            if any(a not in s and b in s for a,b in g.edges()):continue
            out.append((sum(weights[i] for i in s),sorted(s)))
    return sorted(out)

def maximum_ideal(g,weights):
    # Maximum-weight predecessor-closed set via integral min-cut.
    h=nx.DiGraph();source='source';sink='sink';h.add_nodes_from([source,sink,*g.nodes]);pos=sum(max(0,w) for w in weights);inf=sum(map(abs,weights))+1
    for i,w in enumerate(weights):
        if w>0:h.add_edge(source,i,capacity=w)
        elif w<0:h.add_edge(i,sink,capacity=-w)
    for a,b in g.edges():
        if a!=b:h.add_edge(b,a,capacity=inf)
    cut,(left,right)=nx.minimum_cut(h,source,sink);ideal=sorted(left-{source});assert all(a in ideal or b not in ideal for a,b in g.edges());assert sum(weights[i] for i in ideal)==pos-cut
    return pos-cut,ideal

def bound_certificate(g,weights):
    gain,ideal=maximum_ideal(g,weights)
    if gain>0:return dict(status='unbounded',gain=gain,ideal=ideal)
    dist=dict(nx.all_pairs_dijkstra_path_length(g,weight='lag'));slack={i:max(d[i] for d in dist.values() if i in d) for i in g.nodes};extra=sum(max(0,weights[i])*slack[i] for i in g.nodes)
    return dict(status='bounded',gain=0,slack=slack,extra_population_bound=extra)

def instantiate(u,trace,t,periods):
    # Repeat fixed end->start mapping, rather than reselecting arbitrary automorphisms.
    initial=clone(u);c=Raw(u);tok=Tokens(u);r=Run(u,tok);rep=clone(u);m=len(trace);maps={a:a for a in u.agents};endmap={int(a):b for a,b in t['mapping'].items()};weight=[];expected=[];wiretags=[set() for _ in t['wires']]
    # Record stable slot lineage of newborn agents in a single template period.
    template=[]
    for p in trace:
        p=tuple(p);n=rep.next_id;rep.rewrite(*p);template.append((p,list(range(n,rep.next_id))))
    for k in range(periods):
        for j,(p,births) in enumerate(template):
            actual=tuple(sorted(maps[a] for a in p));n=c.u.next_id;c.step(actual);r.step(actual);e=k*m+j
            tags=set().union(*({k*m+x} if x>=0 else wiretags[-x-1] for x in t['parents'][j]));assert tags==set(c.parents[e]);expected.append(sorted(tags))
            for a in p:del maps[a]
            for slot,a in enumerate(births):maps[a]=n+slot
        maps={a:maps[b] for a,b in endmap.items()};assert verify_mapping(initial,c.u,maps)
        wiretags=[set().union(*({k*m+x} if x>=0 else wiretags[-x-1] for x in tags)) for tags in t['boundary']]
        assert all(wiretags[i]==c.labels[edge((maps[a],j),(maps[b],l))] for i,((a,j),(b,l)) in enumerate(t['wires']))
    return c,tok,r,expected

def certify(u,trace,periods=32):
    t=transducer(u,trace);g=phase_graph(t);ideals=all_ideals(g,t['weights']);gain,phases=ideals[-1];certificate=bound_certificate(g,t['weights']);assert certificate['gain']==gain;c,tok,r,expected=instantiate(u,trace,t,periods);m=len(trace);chosen=[e for e in range(len(r.events)) if e%m in phases];v=Run(u,tok);pops=[len(u.agents)];done=set()
    for e in chosen:
        assert set(expected[e])<=done;assert ready(v,r.events[e]);v.execute(r.events[e]);done.add(e);pops.append(len(v.u.agents))
    assert pops[-1]==len(u.agents)+gain*periods
    return dict(transducer=t,bound_certificate=certificate,phase_edges=[[a,b,d['lag']] for a,b,d in sorted(g.edges(data=True))],scc=[sorted(s) for s in nx.strongly_connected_components(g)],ideals=ideals,max_gain=gain,selected_phases=phases,periods=periods,pump_steps=len(chosen),population=pops,pump_terminal=v.u.state(),unfolded_events=len(expected))

def experiment():
    rows=[];stats=Counter()
    for r in read('g115_certificates.json')['rows']:
        u=clone(r['initial']);trace=[e['pair'] for e in r['period']];z=certify(u,trace);rows.append(dict(initial=u.state(),trace=trace,**z));stats['roots']+=1;stats['unfolded_events']+=z['unfolded_events'];stats['pump_steps']+=z['pump_steps'];stats['positive_ideal']+=z['max_gain']>0
        print(z['phase_edges'],z['ideals'],z['population'][-1],flush=True)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=experiment();write('g119_period.json',z);print(z['stats'])
