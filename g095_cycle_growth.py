"""Directed cycles of active mixed pairs are closed under commutation.
Arc A -> B means gamma(A).aux_i -- delta(B).aux_j.
Each original pair commutes once; the selected arcs become new mixed pairs.
Internal grid wires give a directed cycle in the same cyclic order.
"""
from genesis_kernel import Universe
from g064_recurrence import native_step,canon
from collections import Counter
import json

def directed_cycle(u):
    ps={};d_to_g={}
    for a,b in u.active_pairs():
        if {u.agents[a],u.agents[b]}=={'gamma','delta'}:
            if u.agents[a]=='delta':a,b=b,a
            ps[a]=b;d_to_g[b]=a
    adj={a:[] for a in ps}
    for a in ps:
        for i in (1,2):
            b=u.wires.get((a,i))
            if b and b[1] in (1,2) and b[0] in d_to_g:adj[a].append((d_to_g[b[0]],i,b[1]))
    # Simple cycle via DFS on directed adjacency.
    seen=set();path=[];stack={}
    def dfs(a):
        seen.add(a);stack[a]=len(path)
        for b,i,j in adj[a]:
            edge=(a,ps[a],i,b,ps[b],j)
            if b in stack:return path[stack[b]:]+[edge]
            if b not in seen:
                path.append(edge);r=dfs(b);path.pop()
                if r:return r
        stack.pop(a);return None
    for a in adj:
        if a not in seen:
            c=dfs(a)
            if c:return c
    return None

def round_step(u,cycle):
    # Each record gamma A, delta A, outgoing aux i, gamma B, delta B, incoming aux j.
    assert all(u.wires[(a,0)]==(d,0) and u.wires[(a,i)]==(e,j) for a,d,i,b,e,j in cycle)
    assert all(cycle[k][3]==cycle[(k+1)%len(cycle)][0] for k in range(len(cycle)))
    assert len({x[0] for x in cycle})==len(cycle)
    births={};trace=[]
    for a,d,*_ in cycle:
        births[a]=u.next_id;trace.append(native_step(u,tuple(sorted((a,d)))))
    # New mixed pair for arc A->B: delta child of A, gamma child of B.
    # New gamma aux i_next? For arc A->B, gamma child of B (index j),
    # connects to delta child of B (index i_B) at gamma aux i_B, delta aux j.
    out=[]
    for k,(a,d,i,b,e,j) in enumerate(cycle):
        _,_,ib,c,_,jc=cycle[(k+1)%len(cycle)]
        ga=births[b]+2+j-1;da=births[a]+i-1
        gb=births[c]+2+jc-1;db=births[b]+ib-1
        out.append((ga,da,ib,gb,db,j))
    assert all(u.wires[(a,0)]==(d,0) and u.wires[(a,i)]==(e,j) for a,d,i,b,e,j in out)
    return out,trace

def find(initial,steps=64,rounds=64):
    u=Universe.from_state(initial);u.capacity=4096;u.fuel=4096;start=u.state();prefix=[]
    for i in range(steps+1):
        c=directed_cycle(u)
        if c:
            at=u.state();trace=[];k=len(c);initial_cycle=c
            for _ in range(rounds):c,log=round_step(u,c);trace+=log
            assert len(u.agents)==len(at['agents'])+2*k*rounds
            return dict(status='cycle_growth_proof',initial=start,prefix=prefix,cycle=initial_cycle,cycle_length=k,rounds=rounds,growth_trace=trace,terminal=u.state())
        if i==steps:break
        p=next((p for p in u.active_pairs() if {u.agents[x] for x in p}=={'gamma','delta'}),None)
        if p is None:break
        prefix.append(native_step(u,p))
    return dict(status='not_found',initial=start,prefix=prefix,terminal=u.state())

def experiment():
    rows=[]
    for r in json.load(open('g095_growth.json')):
        rows.append(dict(group=r['group'],index=r['index'],duplicate=r['duplicate'],**find(r['initial'])))
    return rows
if __name__=='__main__':
    rows=experiment();print(Counter((r['group'],r['status'],r.get('cycle_length')) for r in rows));print(Counter(len(r['prefix']) for r in rows));open('g095_cycle_growth.json','w').write(json.dumps(rows,separators=(',',':'))+'\n')
