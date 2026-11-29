"""Causal routing and repeatable withholding/release in native recurrent covers."""
import json,random,heapq
from collections import defaultdict
from pathlib import Path
from g148_cover import clone,comp
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g134_demo import reference
from g135_identity import State
from g064_recurrence import rooted
import networkx as nx

def native_graph(r):
    w=r['witness'];return phase_graph(fixed_transducer(clone(w['initial']),w['trace'],{int(a):b for a,b in w['mapping'].items()}))
def routing_graph(g,d):
    groups=defaultdict(list);adj=defaultdict(list);omitted=0
    for a,b,l in g.edges(data='lag'):groups[a//d,b//d,l].append((a%d,b%d))
    for (a,b,l),pairs in sorted(groups.items()):
        if len(pairs)!=d or len({x for x,y in pairs})!=d or len({y for x,y in pairs})!=d:omitted+=1;continue
        adj[a].append((b,l,tuple(dict(pairs)[i] for i in range(d))))
    return adj,omitted

def routes(adj,d):
    I=tuple(range(d));start=(0,I);best={start:(0,0)};prev={};q=[(0,0,0,I)]
    while q:
        l,n,a,p=heapq.heappop(q)
        if best[a,p]!=(l,n):continue
        for b,k,z in adj[a]:
            t=(b,comp(z,p));cost=(l+k,n+1)
            if t not in best or cost<best[t]:best[t]=cost;prev[t]=((a,p),(a,b,k,z));heapq.heappush(q,(*cost,*t))
    out=[]
    for (a,p),cost in sorted(best.items()):
        if a or p==I:continue
        v=(a,p);path=[]
        while v!=start:v,e=prev[v];path.append(e)
        out.append(dict(permutation=p,lag=cost[0],length=cost[1],path=path[::-1]))
    return out

def edge(a,b):return tuple(sorted((a,b)))
def provenance(w,d,periods):
    """Independent strand contraction: raw event tags and transitive source influence bits."""
    u=clone(w['initial']);ev,_=reference(dict(witness=w,initial_population=len(u.agents)),periods);s=State(u);tags={edge(a,b):(0,0) for a,b in s.u.wires.items() if a<b};raw=[];influence=[]
    for t,(e,tokens) in enumerate(ev.items()):
        v=s.u;a,b=s.active()[frozenset(tokens)];k,l=v.agents[a],v.agents[b];n=v.next_id;dead={a,b};bd={(x,i) for x in dead for i in (1,2)}
        par,mask=tags[edge((a,0),(b,0))];raw.append(par);influence.append(mask);tag=(1<<t,mask|(1<<t if t<d else 0));new={w:z for w,z in tags.items() if not any(x[0] in dead for x in w)};adj=defaultdict(list)
        def add(x,y,z):adj[x].append((y,z));adj[y].append((x,z))
        for x in bd:
            y=v.wires.get(x)
            if y is not None and (y not in bd or x<y):add(x,y,tags[edge(x,y)])
        if k==l:
            for i,j in (((1,2),(2,1)) if k=='gamma' else ((1,1),(2,2))):add((a,i),(b,j),tag)
        else:
            if k=='delta':a,b=b,a
            for i,x in enumerate(((a,1),(a,2),(b,1),(b,2))):add(x,(n+i,0),tag)
            for x,y in (((n,1),(n+2,1)),((n,2),(n+3,1)),((n+1,1),(n+2,2)),((n+1,2),(n+3,2))):new[edge(x,y)]=tag
        seen=set()
        for x in adj:
            if x in seen:continue
            stack=[x];seen.add(x);ends=[];r=m=0
            for p in stack:
                if p not in bd:ends.append(p)
                for q,(rr,mm) in adj[p]:
                    r|=rr;m|=mm
                    if q not in seen:seen.add(q);stack.append(q)
            assert len(ends)<=2
            if len(ends)==2:new[edge(*ends)]=(r,m)
        s.step(tuple(sorted((a,b))),e);assert set(new)=={edge(a,b) for a,b in s.u.wires.items() if a<b};tags=new
    return raw,influence

MAXIMUM={c['id']:c['maximum'] for c in json.loads(Path('g136_cores.json').read_text())['rows']}
def role_test(r):
    w=r['witness'];u=clone(w['initial']);d=r['degree'];N=len(u.agents);T=len(w['trace']);g=native_graph(r);adj,omitted=routing_graph(g,d);rs=routes(adj,d)
    code,_=rooted(u,min(u.agents));aut=sum(rooted(u,a)[0]==code for a in u.agents)
    pairs=[tuple(p) for p in w['trace'][:d]];assert all(p in u.active_pairs() for p in pairs);signatures=[tuple(sorted(rooted(u,a)[0] for a in p)) for p in pairs]
    D={s:nx.single_source_dijkstra_path_length(g,s,weight='lag') for s in range(d)};periods=max(4,max(max(x.values()) for x in D.values())+3,max((z['lag'] for z in rs),default=0)+2)
    raw,infl=provenance(w,d,periods);checks=0
    for z in rs:
        for s in range(d):
            a=s;k=0
            for v,b,l,p in z['path']:
                assert a//d==v;dst=b*d+p[a%d];t=k*T+a;k+=l;assert raw[k*T+dst]>>t&1,(r['id'],r['mode'],v,b,l,s);checks+=1;a=dst
            assert a==z['permutation'][s] and k==z['lag'] and infl[k*T+a]>>s&1
    arrivals=[]
    for s in range(d):
        line=[]
        for j in range(T):
            k=next(k for k in range(periods) if (k*T+j==s or infl[k*T+j]>>s&1));assert k==D[s][j],(r['id'],r['mode'],s,j,k,D[s][j]);line.append(k)
        arrivals.append(line)
    assert all(m==(1<<d)-1 for m in infl[-T:]),(r['id'],r['mode'],periods)
    results=[];rng=random.Random(149000+T+d);ev,_=reference(dict(witness=w,initial_population=N),periods*3+3);lookup={frozenset(p):e for e,p in ev.items()};assert len(ev)==len(lookup)
    for src in range(d):
        s=State(u);ref=State(u);K=0;cycles=[];predicted={divmod(i,T) for i,m in enumerate(infl) if i!=src and not(m>>src&1)}
        assert predicted and max(k for k,j in predicted)<periods-1
        for cycle in range(3):
            blocked=(K,src);assert frozenset(ev[blocked]) in s.active();start=set(s.done);peak=len(s.u.agents);steps=0
            while True:
                ps=s.active();assert all(p in lookup for p in ps);choices=[p for p in ps if lookup[p]!=blocked]
                if not choices:assert len(ps)==1 and lookup[next(iter(ps))]==blocked;break
                p=rng.choice(choices);s.step(ps[p],lookup[p]);steps+=1;peak=max(peak,len(s.u.agents));assert peak<=d*MAXIMUM[r['id']] and steps<=len(predicted)
            assert {(k-K,j) for k,j in s.done-start}==predicted
            end=max([K]+[k for k,j in s.done-start])+1;s.step(s.active()[frozenset(ev[blocked])],blocked);completion=1
            for k in range(K,end):
                for j in range(T):
                    e=(k,j);p=frozenset(ev[e])
                    if e not in s.done:s.step(s.active()[p],e);completion+=1;peak=max(peak,len(s.u.agents))
                    ref.step(ref.active()[p],e)
            assert s.graph()==ref.graph() and len(s.u.agents)==N and peak<=d*MAXIMUM[r['id']]
            cycles.append(dict(start_period=K,end_period=end,withheld_steps=steps,release_steps=completion,peak=peak,remaining_enabled=1));K=end
        results.append(dict(source=src,first_arrival=arrivals[src],cycles=cycles,unblocked_occurrences=len(predicted)))
    return dict(id=r['id'],mode=r['mode'],degree=d,period=T,automorphisms=aut,deck=r['deck'],distinct_initial_event_roles=len(set(signatures)),complete_edge_matchings=sum(map(len,adj.values())),ambiguous_edge_groups=omitted,route_group_size=len(rs)+1,routes=rs,route_edge_checks=checks,provenance_periods=periods,provenance_steps=len(raw),arrival_checks=d*T,arrival_matrix=[[arrivals[i][j] for j in range(d)] for i in range(d)],results=results)
if __name__=='__main__':
    out=[]
    for r in json.loads(Path('g148_cover.json').read_text())['representatives']:
        z=role_test(r);out.append(z);print({k:v for k,v in z.items() if k not in ('routes','results')},flush=True);Path('g149_routing.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n')
