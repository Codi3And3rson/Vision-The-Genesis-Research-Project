"""Alternative indexed role encodings using the unchanged kernel."""
from collections import Counter
from itertools import product
from pathlib import Path
import json,random,sys
from genesis_kernel import Universe
from g064_recurrence import verify_mapping
from g066_exchange import induced
from g077_synthesis import tree_candidates,calibration,clone
from g076_boundary import audit as parent_audit
ROOT=Path(__file__).resolve().parent
SHAPES={'loops':(((1,1),(1,2)),((2,1),(2,2))), 'cross':(((1,1),(2,2)),((1,2),(2,1))), 'parallel':(((1,1),(2,1)),((1,2),(2,2)))}
ENCODINGS=[(a,b,s) for s in SHAPES for a,b in product(('gamma','delta'),repeat=2)]
def make(kinds,edges,encoding):
    a,b,s=encoding;u=Universe(capacity=24,fuel=18)
    for k in (a,b,*kinds,'delta','delta','gamma','delta','delta'):u.new_agent(k)
    for p,q in (*SHAPES[s],((8,1),(9,1)),((8,2),(10,1)),*edges):u.connect(p,q)
    return u

def audit(u,limit=3000,literal=False):
    initial=u.state();floor=u.next_id;target=induced(u,[1,2]);memo={};states=0;examples={};peak=len(u.agents)
    def visit(v,received,trace):
        nonlocal states,peak
        key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,received)
        if not literal and key in memo:return memo[key]
        if states>=limit:return Counter(node_bound=1)
        states+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs()
        ports=[v.wires.get((m,1)) for m in (6,7)]
        roles=[p[0] for p in ports if p and p[1]==0 and p[0]>=floor]
        ready=len(roles)==2 and len(set(roles))==2 and verify_mapping(target,induced(v,roles),dict(zip((1,2),roles)))
        hit=next((p for p in pairs if 8 in p),None);error=None
        if hit:
            c=next(a for a in hit if a!=8)
            if not (ready and c>=floor and c not in roles and v.agents[c]=='gamma' and v.wires.get((c,1))==(c,2) and set(v.agents)=={6,7,8,9,10,*roles,c} and pairs==[hit]):error='receiver_before_exact_regeneration'
        if received and (not ready or v.wires.get((9,1))!=(10,1)):error='lost_role_or_record'
        if any(set(p)&{6,7,9,10} for p in pairs):error='passive_fixture_active'
        if error:label='unsafe_prefix';out=Counter({label:1})
        elif not pairs:
            good=received and ready and set(v.agents)=={6,7,9,10,*roles} and v.wires.get((9,1))==(10,1) and all(v.agents.get(m)=='delta' and all((m,p) not in v.wires for p in (0,2)) for m in (6,7,9,10))
            label='strict' if good else 'terminal_reject';out=Counter({label:1})
        elif not v.fuel:label='fuel_bound';out=Counter({label:1})
        else:
            label=None;out=Counter()
            for p in pairs:
                if {v.agents[a] for a in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=clone(v);w.rewrite(*p);out.update(visit(w,received or 8 in p,trace+[p]))
        if label:examples.setdefault(label,dict(pairs=trace,state=v.state(),error=error,roles=roles,enabled=pairs))
        if not literal:memo[key]=out
        return out
    counts=visit(u,False,[])
    return dict(counts=dict(counts),states=states,peak=peak,examples=examples,initial=initial)

def delta_probe(active=False):
    u=Universe(capacity=12,fuel=8)
    for k in ('delta','gamma','delta','gamma'):u.new_agent(k)
    for p,q in (((1,1),(1,2)),((3,1),(3,2)),((1,0),(2,0)),((2,1),(3,0)),((2,2),(4,0 if active else 1))):u.connect(p,q)
    initial=u.state();paths=[]
    def visit(v,trace):
        hit=next((p for p in v.active_pairs() if 4 in p),None)
        if hit:
            a=next(a for a in hit if a!=4);paths.append(dict(pairs=trace,final=v.state(),strict=False,early=v.wires.get((a,1))!=(a,2)));return
        if not v.active_pairs():
            p=v.wires.get((4,1));a=p[0] if p else None
            good=(set(v.agents)=={4,a} and a>=5 and p[1]==0 and v.agents[a]=='delta' and v.wires.get((a,1))==(a,2))
            paths.append(dict(pairs=trace,final=v.state(),strict=good,successor=a));return
        for p in v.active_pairs():
            w=clone(v);w.rewrite(*p);visit(w,trace+[p])
    visit(u,[]);return dict(initial=initial,paths=paths)

def run_encoding(index,templates):
    encoding=ENCODINGS[index];c=Counter();rows=[];witnesses=[]
    sample=200 if index>=9 else 2000;limit=300 if index>=9 else 3000
    indices=range(len(templates)) if encoding[2]=='loops' else sorted(random.Random(8001+index).sample(range(len(templates)),sample))
    for i in indices:
        k,e=templates[i];a=audit(make(k,e,encoding),limit=limit);c.update(a['counts']);c['states']+=a['states'];c['configurations']+=1
        strict=a['counts'].get('strict',0);row=dict(template=i,counts=a['counts'],states=a['states']);rows.append(row)
        if strict:
            c['any_strict']+=1
            if strict==sum(a['counts'].values()):
                c['all_strict']+=1;witnesses.append(dict(row=row,kinds=k,edges=e,audit=a))
    print(encoding,c,flush=True);return dict(encoding=encoding,summary=dict(c),rows=rows,witnesses=witnesses,node_limit=limit,sample_size=len(rows))

def templates():return [(k,e) for k,e,_ in tree_candidates()]
def run(indices=range(12)):
    ts=templates();return [run_encoding(i,ts) for i in indices]
if __name__=='__main__':
    ts=templates()
    for i in map(int,sys.argv[1:]):
        r=run_encoding(i,ts);(ROOT/f'g080_part{i}.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
