"""Native alternative-encoding handoff synthesis. No graph edits after initialization."""
from collections import Counter
from itertools import product,combinations
from pathlib import Path
import json,random
from genesis_kernel import Universe,ARITY
from g064_recurrence import matchings,rooted,verify_mapping,native_step
from g066_exchange import induced
from g077_synthesis import clone
ROOT=Path(__file__).resolve().parent

def build(kinds,edges,cut=None):
    u=Universe(capacity=24,fuel=20)
    for k in ('delta',*kinds,'delta','gamma','delta','delta'):u.new_agent(k)
    p=len(kinds);dock,rec,m,k=range(p+2,p+6)
    all_edges=(((1,1),(1,2)),((1,0),(2,0)),((rec,1),(m,1)),((rec,2),(k,1)),*edges)
    for i,(a,b) in enumerate(all_edges):
        if i!=cut:u.connect(a,b)
    return u,(dock,rec,m,k),all_edges

def audit(u,fixtures,limit=1000,literal=False):
    dock,rec,m,k=fixtures;floor=u.next_id;target=induced(u,[1]);memo={};states=0;peak=len(u.agents);examples={}
    def visit(v,received,trace):
        nonlocal states,peak
        key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,received)
        if not literal and key in memo:return memo[key]
        if states>=limit:return Counter(node_bound=1)
        states+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();p=v.wires.get((dock,1));a=p[0] if p and p[1]==0 else -1
        ready=a>=floor and v.agents.get(a)=='delta' and v.wires.get((a,1))==(a,2)
        hit=next((p for p in pairs if rec in p),None);error=None
        if hit:
            c=next(x for x in hit if x!=rec)
            if not (ready and c>=floor and c!=a and v.agents[c]=='gamma' and v.wires.get((c,1))==(c,2) and set(v.agents)=={dock,rec,m,k,a,c} and pairs==[hit]):error='receiver_before_full_cleanup'
        if any(set(p)&{dock,m,k} for p in pairs):error='fixture_active'
        if received and (not ready or v.wires.get((m,1))!=(k,1)):error='lost_role_or_record'
        if error:label='unsafe';out=Counter(unsafe=1)
        elif not pairs:
            good=received and ready and set(v.agents)=={dock,m,k,a} and v.wires.get((m,1))==(k,1) and verify_mapping(target,induced(v,[a]),{1:a})
            label='strict' if good else 'terminal_reject';out=Counter({label:1})
        elif not v.fuel:label='fuel_bound';out=Counter(fuel_bound=1)
        else:
            label=None;out=Counter()
            for pair in pairs:
                if {v.agents[x] for x in pair}=={'gamma','delta'} and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=clone(v);w.rewrite(*pair);out.update(visit(w,received or rec in pair,trace+[pair]))
        if label:examples.setdefault(label,dict(pairs=trace,state=v.state(),reason=error,enabled=pairs,successor=a))
        if not literal:memo[key]=out
        return out
    counts=visit(u,False,[]);return dict(counts=dict(counts),states=states,peak=peak,examples=examples,initial=u.state())

def candidates3():
    for tail in product(('gamma','delta','epsilon'),repeat=2):
        kinds=('gamma',*tail);ports=[(2,1),(2,2),(5,1),(6,0),*((a,p) for a,k in zip((3,4),tail) for p in range(ARITY[k]+1))]
        for edges in matchings(ports,True):
            used={p for edge in edges for p in edge}
            if not {(5,1),(6,0)}<=used:continue
            if any({a,b}=={(5,1),(6,0)} for a,b in edges):continue
            u,f,_=build(kinds,edges)
            if len(rooted(u,1)[1])!=len(u.agents):continue
            yield kinds,edges,u,f

def candidates5(count=20000):
    rng=random.Random(8101);seen=set()
    while len(seen)<count:
        kinds=('gamma',*rng.choices(('gamma','delta'),k=4));ports=[(2,1),(2,2),(7,1),(8,0),*((a,p) for a in range(3,7) for p in range(3))]
        rng.shuffle(ports);edges=tuple(sorted(tuple(sorted((a,b))) for a,b in zip(ports[::2],ports[1::2])))
        if (kinds,edges) in seen:continue
        u,f,_=build(kinds,edges)
        if len(rooted(u,1)[1])!=len(u.agents):continue
        if len(u.active_pairs())!=1:continue
        seen.add((kinds,edges));yield kinds,edges,u,f

def search(gen,limit=400):
    total=Counter();rows=[];witnesses=[]
    for kinds,edges,u,f in gen:
        a=audit(u,f,limit);c=a['counts'];total.update(c);total['states']+=a['states'];total['configurations']+=1
        good=c.get('strict',0);bad=c.get('unsafe',0)+c.get('terminal_reject',0)
        total['rejected']+=bool(bad);total['inconclusive']+=not bad and good!=sum(c.values());total['all_strict']+=bool(good and good==sum(c.values()));total['any_strict']+=bool(good)
        row=dict(kinds=kinds,edges=edges,counts=c,states=a['states']);rows.append(row)
        if good:
            witnesses.append(dict(row=row,audit=a))
            if good==sum(c.values()):print('POSITIVE',row,flush=True);break
    return dict(summary=dict(total),rows=rows,witnesses=witnesses)
if __name__=='__main__':
    import sys
    size=int(sys.argv[1]);result=search(candidates3() if size==3 else candidates5(int(sys.argv[2])),limit=250)
    (ROOT/f'g081_search{size}.json').write_text(json.dumps(result,separators=(',',':'))+'\n');print(result['summary'],flush=True)
