"""Inverse mixed construction, with every inverse step independently verified natively."""
from genesis_kernel import Universe
from g136_interfaces import wirelist,cut,gate,combine
from g136_cores import components
from g135_identity import clone,canon
from itertools import combinations,permutations

def squares(u):
    for p,sym in sorted(u.agents.items()):
        if sym!='delta':continue
        a=u.wires.get((p,1));b=u.wires.get((p,2))
        if not a or not b or a[1]!=1 or b[1]!=1:continue
        r,s=a[0],b[0]
        if r==s or u.agents[r]!='gamma' or u.agents[s]!='gamma':continue
        c=u.wires.get((r,2));d=u.wires.get((s,2))
        if not c or not d or c[1]!=1 or d[1]!=2 or c[0]!=d[0]:continue
        q=c[0]
        if q!=p and u.agents[q]=='delta':yield p,q,r,s

def compress(u,sq):
    p,q,r,s=sq;assert sq in list(squares(u));v=clone(u);a=v.next_id;b=a+1
    links=wirelist(v);dead=set(sq);mapping={(p,0):(a,1),(q,0):(a,2),(r,0):(b,1),(s,0):(b,2)}
    for x,y in links:
        if x[0] in dead or y[0] in dead:cut(v,x,y)
    for z in dead:del v.agents[z]
    assert v.new_agent('gamma')==a and v.new_agent('delta')==b;v.connect((a,0),(b,0))
    for x,y in links:
        if x[0] not in dead and y[0] not in dead:continue
        if (x[0] in dead and x not in mapping) or (y[0] in dead and y not in mapping):continue
        v.connect(mapping.get(x,x),mapping.get(y,y))
    w=clone(v);n=w.next_id;assert w.rewrite(a,b)=='gamma-delta';f={p:n,q:n+1,r:n+2,s:n+3};f.update({z:z for z in u.agents if z not in dead})
    assert {f[z]:k for z,k in u.agents.items()}==w.agents
    assert { (f[z],i):(f[t],j) for (z,i),(t,j) in u.wires.items()}==w.wires
    return v,(a,b),f

def attach_second(v,s):
    """Find two cuts such that an added same-species gate completes a square with s."""
    sp=v.agents[s];other='gamma' if sp=='delta' else 'delta'
    x=v.wires.get((s,1));y=v.wires.get((s,2))
    if not x or not y or x[1]!=y[1] or x[1] not in (1,2) or x[0]==y[0] or any(v.agents[z[0]]!=other for z in (x,y)):return
    a=(x[0],3-x[1]);b=(y[0],3-y[1]);c=v.wires.get(a);d=v.wires.get(b)
    if not c or not d or len({a,b,c,d})!=4:return
    w=clone(v);cut(w,a,c);cut(w,b,d)
    g=gate(w,(a,b,c,d) if sp=='delta' else (a,b,d,c),sp)
    for sq in squares(w):
        if s in sq and g[0] in sq:yield w,g,sq

def candidates(a,b):
    """Enumerate every ordered first gate orientation and targeted second gate."""
    u,groups=combine(a,b);wa=[w for w in wirelist(u) if w[0][0] in groups[0]];wb=[w for w in wirelist(u) if w[0][0] in groups[1]]
    stats={'first_gates':0,'squares':0,'qualified':0};out=[];keys=set()
    for (x,y),(c,d) in __import__('itertools').product(wa,wb):
        for sp in ('gamma','delta'):
            for a1,b1 in ((x,y),(y,x)):
                for c1,d1 in ((c,d),(d,c)):
                    v=clone(u);cut(v,x,y);cut(v,c,d);g=gate(v,(a1,c1,b1,d1) if sp=='delta' else (a1,c1,d1,b1),sp);stats['first_gates']+=1
                    for z in g:
                        for w,h,sq in attach_second(v,z):
                            stats['squares']+=1
                            if len(set(sq)&set(g))!=1 or len(set(sq)&set(h))!=1:continue
                            if any(x[0] in set(g)|set(h) and y[0] in set(g)|set(h) and x[1]!=0 for x,y in wirelist(w)):continue
                            # Verify the two newborn agents that survive belong to different final cores.
                            born=set(sq)-set(g)-set(h)
                            if len(born)!=2 or not all(len(born&group)==1 for group in groups):continue
                            # Gate order independence, exact target agent IDs and wires.
                            for ps in [(g,h),(h,g)]:
                                t=clone(w)
                                for p in ps:t.rewrite(*p)
                                assert (t.agents,t.wires)==(u.agents,u.wires)
                            root,p,f=compress(w,sq)
                            if len(components(root))!=1:continue
                            t=clone(root);t.rewrite(*p);gs=[tuple(sorted(f[i] for i in pair)) for pair in (g,h)]
                            assert all(q in t.active_pairs() for q in gs)
                            assert all(q not in root.active_pairs() for q in gs)
                            for order in (gs,gs[::-1]):
                                r=clone(t)
                                for q in order:r.rewrite(*q)
                                assert r.agents=={f[i]:s for i,s in u.agents.items()} and r.wires=={(f[i],j):(f[k],l) for (i,j),(k,l) in u.wires.items()}
                                assert len(components(r))==2
                            key=canon(root)
                            if key in keys:continue
                            keys.add(key);stats['qualified']+=1
                            out.append(dict(initial=root.state(),target=u.state(),groups=[sorted(gr) for gr in groups],mixed=p,gates=gs,mapping={i:f[i] for i in u.agents},newborn_targets=sorted(born),species=sp,first_gate=g,second_gate=h,square=sq))
    return stats,out
