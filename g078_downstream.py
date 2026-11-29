"""G078 isolated downstream synthesis with explicit intermediate boundary.
All graphs initialized before native rewrites; observer stops at enabled next input.
"""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import random,json,heapq
from genesis_kernel import Universe
from g064_recurrence import matchings
from g066_exchange import loop
from g076_boundary import audit as integrated_audit
ROOT=Path(__file__).parent
# old source/release/auth: 1,2,3; successor docks:4,5,6; receipt anchor:7;
# existing regenerated core:8; next input:9. 10=y,14=rec.
BASE_KINDS={10:'delta',11:'gamma',12:'delta',13:'gamma',14:'delta',15:'delta',16:'gamma',17:'delta',18:'gamma'}
BASE_EDGES=(((1,0),(10,0)),((10,1),(11,0)),((11,2),(12,0)),((2,0),(11,1)),((12,1),(13,0)),((13,1),(10,2)),((13,2),(14,0)),((14,1),(15,0)),((15,1),(16,0)),((15,2),(7,1)),((16,2),(17,0)),((3,0),(16,1)),((17,1),(18,0)),((8,0),(18,1)),((18,2),(9,0)),((14,2),(4,1)),((12,2),(5,1)),((17,2),(6,1)))
LEAF_PORTS={i:(i,0 if i in (1,2,3,8,9) else 1) for i in range(1,10)}
def build(kinds,edges,cut=None):
    u=Universe(capacity=32,fuel=28)
    u.agents={**{i:('gamma' if i in (1,2,3,8) else 'delta') for i in range(1,10)},**dict(kinds)};u.next_id=max(u.agents)+1
    for i in (1,2,3,8):u.connect((i,1),(i,2))
    for i,(a,b) in enumerate(edges):
        if cut!=i:u.connect(tuple(a),tuple(b))
    u.validate();return u

def clone(u):return Universe(capacity=u.capacity,fuel=u.fuel,agents=u.agents.copy(),wires=u.wires.copy(),next_id=u.next_id,tick=u.tick)
def audit(u,literal=False,limit=1500):
    initial=u.state();floor=u.next_id;memo={};states=0;examples={};why=Counter()
    def ready(v,d):
        p=v.wires.get((d,1));return p[0] if p and p[1]==0 and p[0]>=floor and loop(v,p[0]) else None
    def visit(v,anc,received,receipt_id,trace):
        nonlocal states
        key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,tuple(sorted(anc.items())),received,receipt_id)
        if not literal and key in memo:return memo[key]
        if states>=limit:return Counter(node_bound=1)
        states+=1;pairs=v.active_pairs();roles=[ready(v,d) for d in (4,5,6)];receipt=ready(v,7);errors=[]
        # Birth ancestry records actual parent roles, not terminal shape alone.
        if receipt_id is not None and receipt!=receipt_id:errors.append('receipt_lost')
        if receipt is not None and (not received or not anc.get(receipt,0)&1):errors.append('receipt_before_reception_or_wrong_lineage')
        if receipt is not None and receipt_id is None:receipt_id=receipt
        for i,a in enumerate(roles):
            if a is not None and not anc.get(a,0)&(1<<i):errors.append('wrong_role_lineage')
        for p in pairs:
            pp=set(p)
            if 1 in pp and (p!=(1,10) or not loop(v,1)):errors.append('source_wrong_input')
            if 2 in pp:
                # A fully formed native source carrier must already exist.
                if 1 in v.agents or not any(a>=floor and loop(v,a) and anc.get(a,0)&1 and a not in roles for a in v.agents):errors.append('release_before_source_carrier')
            if 14 in pp:
                a=next(x for x in p if x!=14)
                if received or not loop(v,a) or a<floor or not anc.get(a,0)&1 or roles[1] is None or 2 in v.agents:errors.append('receiver_before_release')
            if 3 in pp and (receipt_id is None or not all(roles[:2]) or not received):errors.append('authorization_before_receipt')
            if pp&{4,5,6,7}:errors.append('passive_dock_active')
            if pp&{8,9} and pp!={8,9}:errors.append('continuation_wrong_partner')
        if (8,9) in pairs:
            final=set(roles+[receipt_id]);good=(None not in final and len(final)==4 and received and set(v.agents)==set(range(4,10))|final and all(v.agents[i]==('gamma' if i==8 else 'delta') for i in range(4,10)) and all((d,p) not in v.wires for d in (4,5,6,7) for p in (0,2)) and pairs==[(8,9)])
            if not good:errors.append('next_input_before_complete_boundary')
        if errors:label='unsafe_prefix';why.update(set(errors));out=Counter({label:1})
        elif (8,9) in pairs:label='strict';out=Counter({label:1})
        elif not pairs:label='terminal_reject';out=Counter({label:1})
        elif not v.fuel:label='fuel_bound';out=Counter({label:1})
        else:
            label=None;out=Counter()
            for p in pairs:
                mixed={v.agents[a] for a in p}=={'gamma','delta'}
                if mixed and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=clone(v);aa=dict(anc);mask=0
                for a in p:mask|=aa.pop(a,0)
                w.rewrite(*p)
                for a in set(w.agents)-set(v.agents):aa[a]=mask
                out.update(visit(w,aa,received or 14 in p,receipt_id,trace+[p]))
        if label:examples.setdefault(label,dict(pairs=trace,state=v.state(),errors=errors,roles=roles,receipt=receipt_id))
        if not literal:memo[key]=out
        return out
    c=visit(u,{1:1,2:2,3:4},False,None,[])
    return dict(counts=dict(c),states=states,reasons=dict(why),examples=examples,initial=initial)

def normalize(edges):return tuple(sorted(tuple(sorted(e)) for e in edges))
def connected(kinds,edges):
    ns=set(range(1,10))|set(kinds);seen={1}
    while True:
        old=len(seen)
        for a,b in edges:
            if a[0] in seen or b[0] in seen:seen.update((a[0],b[0]))
        if len(seen)==old:return seen==ns

def reductions():
    # All two-agent deletions except fixed input and receiver. All maximum
    # rematchings of freed ports, then all type assignments on remaining 5 helpers.
    seen=set()
    for dead in combinations(sorted(set(BASE_KINDS)-{10,14}),2):
        ports=sorted(p for e in BASE_EDGES for p,q in (e,e[::-1]) if p[0] not in dead and q[0] in dead)
        kept=[e for e in BASE_EDGES if all(p[0] not in dead for p in e)]
        for joins in matchings(ports,False):
            edges=normalize(kept+list(joins));ids=sorted(set(BASE_KINDS)-set(dead))
            if not connected(ids,edges):continue
            for types in product(('gamma','delta'),repeat=5):
                kinds={10:'delta',14:'delta',**dict(zip([a for a in ids if a not in (10,14)],types))}
                k=(tuple(sorted(kinds.items())),edges)
                if k not in seen:seen.add(k);yield kinds,edges

def random_trees(n=12000,seed=7801):
    rng=random.Random(seed);seen=set();ids=(10,11,12,13,14,15,16)
    while len(seen)<n:
        seq=list(ids)*2;rng.shuffle(seq);deg=Counter(seq);heap=[a for a in range(1,17) if not deg[a]];heapq.heapify(heap);es=[]
        for a in seq:
            b=heapq.heappop(heap);es.append((a,b));deg[a]-=1
            if not deg[a]:heapq.heappush(heap,a)
        es.append(tuple(heap))
        # Relabel the packet neighbor of source as input 10.
        neighbor=next(b if a==1 else a for a,b in es if 1 in (a,b))
        if neighbor==14:continue
        def rel(a):return 10 if a==neighbor else neighbor if a==10 else a
        es=[(rel(a),rel(b)) for a,b in es];ports=dict(LEAF_PORTS);mp={}
        for a in ids:
            neighbors=[b if x==a else x for x,b in es if a in (x,b)]
            pp=list(range(3));rng.shuffle(pp)
            if a==10:pp[pp.index(0)],pp[neighbors.index(1)]=pp[neighbors.index(1)],0
            for b,p in zip(neighbors,pp):mp[a,b]=(a,p)
        edges=normalize([(mp[a,b] if a in ids else ports[a],mp[b,a] if b in ids else ports[b]) for a,b in es]);kinds={a:('delta' if a in (10,14) else rng.choice(('gamma','delta'))) for a in ids};k=(tuple(sorted(kinds.items())),edges)
        if k in seen:continue
        seen.add(k);yield kinds,edges

def tail_evidence(cal=None):
    cal=cal or audit(build(BASE_KINDS,BASE_EDGES));u=build(BASE_KINDS,BASE_EDGES)
    path=cal['examples']['strict']['pairs']
    for p in path:
        if 14 in p:break
        u.rewrite(*p)
    carrier=next(a for a in u.active_pairs()[0] if a!=14)
    leaves={3,4,6,7,8,9,carrier};helpers={14,15,16,17,18};nodes=leaves|helpers
    edges=[(a,b) for a,b in u.wires.items() if a<b and a[0]!=b[0] and a[0] in nodes and b[0] in nodes]
    degree=Counter(p[0] for e in edges for p in e)
    assert all(degree[a]==1 for a in leaves) and all(degree[a]==3 for a in helpers)
    seen={carrier}
    while True:
        old=len(seen)
        for a,b in edges:
            if {a[0],b[0]}&seen:seen.update((a[0],b[0]))
        if len(seen)==old:break
    assert seen==nodes and len(edges)==len(nodes)-1
    return dict(state=u.state(),carrier=carrier,leaves=sorted(leaves),helpers=sorted(helpers),edges=edges,degree=dict(degree),connected=True,tree=True,steps_to_receipt_ready=u.tick,remaining_steps=len(path)-u.tick,minimum_connected_helpers=len(leaves)-2,whole_downstream_minimum_helpers=9-2)

def run():
    cal=audit(build(BASE_KINDS,BASE_EDGES));print('cal',cal['counts'],cal['states'],cal['reasons'],flush=True)
    assert cal['counts']=={'strict':40},cal['counts']
    results={};witnesses=[]
    for name,gen in [('reduced',reductions()),('independent',random_trees())]:
        rows=[];tot=Counter();states=0
        for kinds,edges in gen:
            a=audit(build(kinds,edges),limit=1000);row=dict(kinds=kinds,edges=edges,counts=a['counts'],states=a['states'],reasons=a['reasons']);rows.append(row);tot.update(a['counts']);states+=a['states']
            if a['counts'].get('strict'):witnesses.append(dict(family=name,row=row,audit=a));print('witness',name,len(rows),a['counts'],flush=True)
            if len(rows)%3000==0:print(name,len(rows),tot,flush=True)
        results[name]=dict(rows=rows,counts=dict(tot),states=states);print(name,len(rows),tot,states,flush=True)
    cuts=[audit(build(BASE_KINDS,BASE_EDGES,cut=i)) for i in range(len(BASE_EDGES))]
    baseline=[integrated_audit(n) for n in (1,2,4,8,16)]
    data=dict(calibration=cal,calibration_cuts=cuts,baseline=baseline,search=results,witnesses=witnesses,tail=tail_evidence(cal))
    (ROOT/'g078_results.json').write_text(json.dumps(data,separators=(',',':'))+'\n');return data
if __name__=='__main__':run()
