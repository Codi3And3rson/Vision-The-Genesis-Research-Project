"""Offline inverse two-wire annihilation and indexed commutation synthesis."""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import json,random
from genesis_kernel import Universe
from g081_handoff import audit as carrier_audit
ROOT=Path(__file__).resolve().parent

def edges(u):return tuple(sorted((a,b) for a,b in u.wires.items() if a<b))
def build(kinds,es):
    u=Universe(capacity=64,fuel=32);u.agents=dict(kinds);u.next_id=max(u.agents)+1
    for a,b in es:u.connect(a,b)
    return u

def target(carrier=False):
    if not carrier:return build([(1,'gamma'),(2,'delta')],[((1,0),(2,0)),((2,1),(2,2))]),(1,),((2,1),(2,2)),((1,0),(2,0))
    return build([(1,'delta'),(2,'gamma'),(3,'delta'),(4,'delta'),(5,'delta'),(6,'gamma')],[((1,1),(5,0)),((5,1),(5,2)),((6,1),(6,2)),((2,0),(6,0)),((2,1),(3,1)),((2,2),(4,1))]),(1,2,3,4),((5,1),(5,2)),((2,0),(6,0))

def inverse_ann(u,e1,e2):
    rest=[e for e in edges(u) if e not in (e1,e2)];a=u.next_id;b=a+1
    for kind in ('gamma','delta'):
        for swap,x,y in product((False,True),repeat=3):
            f,g=(e2,e1) if swap else (e1,e2)
            if x:f=f[::-1]
            if y:g=g[::-1]
            yield build([*u.agents.items(),(a,kind),(b,kind)],[*rest,((a,0),(b,0)),((a,1),f[0]),((b,2 if kind=='gamma' else 1),f[1]),((a,2),g[0]),((b,1 if kind=='gamma' else 2),g[1])]),(a,b)

def inverse_comm(u,exclude=()):
    excluded=set(exclude)
    for p,k in u.agents.items():
        if k!='delta' or p in excluded:continue
        r=u.wires.get((p,1));s=u.wires.get((p,2))
        if not r or not s or r[1]!=1 or s[1]!=1:continue
        r,s=r[0],s[0]
        if r==s or {r,s}&excluded or any(u.agents[x]!='gamma' for x in (r,s)):continue
        q=u.wires.get((r,2))
        if not q or q[1]!=1:continue
        q=q[0]
        if q==p or q in excluded or u.agents[q]!='delta' or u.wires.get((q,2))!=(s,2):continue
        removed={p,q,r,s};a=u.next_id;b=a+1;mp={(p,0):(a,1),(q,0):(a,2),(r,0):(b,1),(s,0):(b,2)}
        es=[(mp.get(x,x),mp.get(y,y)) for x,y in edges(u) if (x[0] not in removed or x in mp) and (y[0] not in removed or y in mp)]
        yield build([(i,k) for i,k in u.agents.items() if i not in removed]+[(a,'gamma'),(b,'delta')],[*es,((a,0),(b,0))]),(a,b)

def key(u,fixtures):
    order=list(fixtures);labels={a:i for i,a in enumerate(order)};rows=[]
    for a in order:
        row=[u.agents[a]]
        for p in range(3):
            b=u.wires.get((a,p))
            if b is None:row.append((-1,-1));continue
            if b[0] not in labels:labels[b[0]]=len(order);order.append(b[0])
            row.append((labels[b[0]],b[1]))
        rows.append(tuple(row))
    return tuple(rows) if len(order)==len(u.agents) else None

def ready(u,fixtures):
    ps=u.active_pairs()
    if not ps or any(set(p)&set(fixtures) for p in ps):return None
    for a,b in [pair for p in ps for pair in (p,p[::-1])]:
        if u.agents[a]=='delta' and u.agents[b]=='gamma' and u.wires.get((a,1))==(a,2):return a,b
    return None

def reindex(u,order):
    order=list(order)+[a for a in u.agents if a not in order];m={a:i+1 for i,a in enumerate(order)}
    return build([(m[a],u.agents[a]) for a in order],[((m[a],p),(m[b],q)) for (a,p),(b,q) in edges(u)]),m

def audit_direct(u,fixture,limit=1200,literal=False):
    floor=u.next_id;memo={};states=0;examples={};peak=len(u.agents)
    def visit(v,trace):
        nonlocal states,peak
        k=(tuple(sorted(v.agents.items())),edges(v),v.next_id,v.tick,v.fuel)
        if not literal and k in memo:return memo[k]
        if states>=limit:return Counter(node_bound=1)
        states+=1;peak=max(peak,len(v.agents));ps=v.active_pairs();hit=next((p for p in ps if fixture in p),None)
        if hit:
            a=next(x for x in hit if x!=fixture);good=a>=floor and v.agents[a]=='delta' and v.wires.get((a,1))==(a,2) and set(v.agents)=={a,fixture} and ps==[hit]
            label='strict' if good else 'unsafe';out=Counter({label:1})
        elif not ps:label='terminal_reject';out=Counter({label:1})
        elif not v.fuel:label='fuel_bound';out=Counter({label:1})
        else:
            label=None;out=Counter()
            for p in ps:
                if {v.agents[a] for a in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=Universe.from_state(v.state());w.rewrite(*p);out.update(visit(w,trace+[p]))
        if label:examples.setdefault(label,dict(pairs=trace,state=v.state(),enabled=ps))
        if not literal:memo[k]=out
        return out
    c=visit(u,[]);return dict(counts=dict(c),states=states,peak=peak,examples=examples,initial=u.state())

def inverse_delta_macro(u,fixtures):
    """Inverse of delta self-loop commutation followed by gamma/gamma cleanup."""
    for p,k in u.agents.items():
        if k!='delta' or p in fixtures:continue
        z=u.wires.get((p,1))
        if not z or z[1]!=2:continue
        q=z[0]
        if q==p or q in fixtures or u.agents[q]!='delta' or u.wires.get((p,2))!=(q,1):continue
        a=u.next_id;b=a+1;mp={(p,0):(a,1),(q,0):(a,2)};removed={p,q}
        es=[(mp.get(x,x),mp.get(y,y)) for x,y in edges(u) if (x[0] not in removed or x in mp) and (y[0] not in removed or y in mp)]
        v=build([(i,k) for i,k in u.agents.items() if i not in removed]+[(a,'gamma'),(b,'delta')],[*es,((a,0),(b,0)),((b,1),(b,2))])
        w=Universe.from_state(v.state());start=w.next_id;w.rewrite(a,b);w.rewrite(start+2,start+3)
        assert key(w,fixtures)==key(u,fixtures)
        yield v,(b,a)

def search(carrier=False,depth=6,beam=100,seed=8201):
    t,fixtures,e1,e2=target(carrier);fix=2 if carrier else 1;rng=random.Random(seed);counts=Counter();rows=[];witnesses=[];seen_candidates=set();frontier=[];seen=set()
    for v,p in inverse_ann(t,e1,e2):
        k=key(v,fixtures)
        if k is None or k in seen:continue
        w=Universe.from_state(v.state());w.rewrite(*p);assert key(w,fixtures)==key(t,fixtures)
        seen.add(k);frontier.append((v,1,0));counts['roundtrips']+=1
    counts['last_predecessors']=len(frontier)
    for d in range(1,depth+1):
        counts[f'layer_{d}_explored']=len(frontier);new={};macros={}
        for u,ann,comm in frontier:
            pair=ready(u,fixtures)
            if pair and comm and ann>comm and not ({5,6} if carrier else {2}) & u.agents.keys():
                k=key(u,fixtures)
                if k not in seen_candidates:
                    seen_candidates.add(k);v,m=reindex(u,[*pair,*fixtures]);v.capacity=32;v.fuel=20
                    r=carrier_audit(v,tuple(m[x] for x in fixtures),limit=1200) if carrier else audit_direct(v,m[fix]);c=r['counts'];counts['candidates']+=1;counts['audited_states']+=r['states'];counts.update(c)
                    good=c.get('strict',0);bad=c.get('unsafe',0)+c.get('terminal_reject',0);counts['rejected']+=bool(bad);counts['inconclusive']+=not bad and good!=sum(c.values());counts['all_strict']+=bool(good and good==sum(c.values()))
                    rows.append(dict(ann=ann,comm=comm,initial=v.state(),fixtures=[m[x] for x in fixtures],counts=c,states=r['states']))
                    if good:witnesses.append(r)
            if d==depth or ann+comm>=depth+2:continue
            def add(v,a,c,p):
                if any(fix in x for x in v.active_pairs()):return
                k=key(v,fixtures)
                if k is None:return
                kk=(k,a,c)
                if kk in new:return
                w=Universe.from_state(v.state());w.rewrite(*p);assert key(w,fixtures)==key(u,fixtures)
                counts['roundtrips']+=1;new[kk]=(v,a,c)
                for mv,mp in inverse_delta_macro(v,fixtures):
                    counts['macro_roundtrips']+=1
                    if ready(mv,fixtures) and not ({5,6} if carrier else {2}) & mv.agents.keys():macros.setdefault(key(mv,fixtures),(mv,a+1,c+1))
            for v,p in inverse_comm(u,fixtures):add(v,ann,comm+1,p)
            if ann<5 and len(u.agents)<len(fixtures)+10:
                es=[e for e in edges(u) if not(carrier and (e[0][0] in (3,4) or e[1][0] in (3,4)))]
                for x,y in combinations(es,2):
                    for v,p in inverse_ann(u,x,y):add(v,ann+1,comm,p)
        counts[f'layer_{d}_generated']=len(new);vals=list(new.values());rng.shuffle(vals)
        vals.sort(key=lambda z:(len(({5,6} if carrier else {2}) & z[0].agents.keys()),not bool(ready(z[0],fixtures) and z[2]),not any(inverse_comm(z[0],fixtures)),len(z[0].active_pairs()),len(z[0].agents)))
        frontier=list(macros.values())+vals[:beam];counts[f'layer_{d}_omitted']=max(0,len(vals)-beam)
        print('layer',carrier,d,len(new),len(frontier),'candidates',counts['candidates'],flush=True)
        if not frontier:break
    return dict(summary=dict(counts),rows=rows,witnesses=witnesses)

if __name__=='__main__':
    import sys
    mode=sys.argv[1];r=search(mode=='carrier',int(sys.argv[2]),int(sys.argv[3]));(ROOT/f'g082_ancestry_{mode}.json').write_text(json.dumps(r,separators=(',',':'))+'\n');print(r['summary'],flush=True)
