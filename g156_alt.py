"""Independent strand projection via endpoint chasing rather than component traversal."""
from g156_skeleton import born_edges

def alt_transfer(w,st,p,ids):
    a,b=p;dead=set(p);aux={}
    if ids:
        if st[a]=='delta':a,b=b,a
        for x,y in zip(((a,1),(a,2),(b,1),(b,2)),[(z,0) for z in ids]):aux[x]=y;aux[y]=x
        fresh={x:y for x,y in born_edges(ids)};fresh.update({y:x for x,y in list(fresh.items())})
    else:
        for i in (1,2):
            x,y=(a,i),(b,3-i if st[a]=='gamma' else i);aux[x]=y;aux[y]=x
        fresh={}
    result=dict(fresh)
    starts=[(a,i) for a in st if a not in dead for i in range(3)]+[(x,0) for x in ids]
    for x in starts:
        y=w.get(x) if x[0] not in ids else w.get(aux[x]);visited=set()
        while y is not None and y[0] in dead:
            if y in visited or y not in aux:y=None;break
            visited.add(y);z=aux[y]
            if z[0] in ids:y=z;break
            y=w.get(z)
        if y is not None and y!=x:result[x]=y
    assert all(result.get(y)==x for x,y in result.items());return result

def alt_solve(st,ev,m,dm,d):
    w={};inv={v:k for k,v in m.items()};D=set(dm.values());P=set(m.values());final={(dm[a],i):(dm[b],j) for (a,i),(b,j) in d.wires.items()}
    for _ in range(64):
        init=w.copy()
        for t,(p,ids) in enumerate(ev):
            a,b=p
            if w.get((a,0),(b,0))!=(b,0) or w.get((b,0),(a,0))!=(a,0):return 'contradiction_principal'
            w=alt_transfer(w,st[t],p,ids)
        for x,y in w.items():
            if x[0] in D and final.get(x)!=y:return 'contradiction_daughter'
            if x[0] in P and y[0] in D:return 'contradiction_cross'
        w={(inv[a],i):(inv[b],j) for (a,i),(b,j) in w.items() if a in inv and b in inv}
        if w==init:return 'partial_fixed_point' if len(w)<3*len(st[0]) else 'complete_fixed_point'
    return 'iteration_limit'
