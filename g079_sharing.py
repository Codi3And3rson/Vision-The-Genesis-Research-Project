"""Cross-boundary packet synthesis with independent reception and ancestry audit.
No host changes after initialization. The observer stops at next input enablement.
"""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import json,random
from genesis_kernel import Universe
from g064_recurrence import matchings,native_step
from g066_exchange import loop
from g074_gated import world as parent_world
from g076_boundary import audit as parent_audit
ROOT=Path(__file__).resolve().parent
# 1..5 old roles, 22..25 successor docks (collector/source/release/auth),
# 26 next delta input (core continuation). 6 input, 11 independent receiver,
# 16 downstream receipt receiver, 19 receipt anchor.
DOCKS=(22,23,24,25); PREP={1,2,6,7,8,9,10,11,22}; DOWN=set(range(1,27))-PREP
P_HELP=(7,8,9,10);D_HELP=(12,13,14,15,17,18,20,21)
def norm(es):return tuple(sorted(tuple(sorted(e)) for e in es))
def base():
    u,r=parent_world(1,True)
    for _ in range(5):u.new_agent('delta')
    for a,b in [((8,1),(22,1)),((16,2),(23,1)),((14,2),(24,1)),((20,2),(25,1)),((21,2),(26,0))]:u.connect(a,b)
    u.capacity=40;u.fuel=32;u.validate()
    return u
BASE=base();EDGES=norm((a,b) for a,b in BASE.wires.items() if a<b)
def build(kinds,edges):
    u=Universe(capacity=40,fuel=32,agents=dict(kinds),next_id=27)
    for a,b in edges:u.connect(a,b)
    u.validate();return u

def clone(v):return Universe(capacity=v.capacity,fuel=v.fuel,agents=v.agents.copy(),wires=v.wires.copy(),next_id=v.next_id,tick=v.tick)
def audit(u,limit=4000,literal=False):
    initial=u.state();floor=u.next_id;memo={};states=0;reasons=Counter();examples={};peak=len(u.agents);best=dict(stage=-1,tick=-1)
    def visit(v,anc,xid,recid,receiptid,coreid,trace):
        nonlocal states,peak
        key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,tuple(sorted(anc.items())),xid,recid,receiptid,coreid)
        if not literal and key in memo:return memo[key]
        if states>=limit:return Counter(node_bound=1)
        states+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();errors=set()
        def native_loop(a,bit):return a is not None and a>=floor and loop(v,a) and bool(anc.get(a,0)&bit)
        def dock(d,bit):
            p=v.wires.get((d,1));return p[0] if p and p[1]==0 and native_loop(p[0],bit) else None
        roles=[dock(d,1<<i) for i,d in enumerate(DOCKS,1)]
        receipt=dock(19,4)
        raw=v.wires.get((19,1))
        if raw and raw[1]==0 and loop(v,raw[0]) and (receipt is None or not anc.get(receipt,0)&32):errors.add('receipt_wrong_native_reception_lineage')
        if receiptid is not None and receipt!=receiptid:errors.add('receipt_lost')
        if receipt is not None:
            if recid is None:errors.add('receipt_before_reception')
            if receiptid is None:receiptid=receipt
        if coreid is not None and not native_loop(coreid,1):errors.add('core_successor_lost')
        if xid is not None and roles[0] is None:errors.add('collector_successor_lost')
        # Once the intermediate carrier is exposed, uniquely identify the
        # regenerated core by native loop ancestry, excluding other roles.
        for p in pairs:
            pp=set(p)
            if 1 in pp and (pp!={1,6} or not loop(v,1)):errors.add('wrong_core_input')
            if 2 in pp:
                candidates=[a for a in v.agents if native_loop(a,1) and a not in roles]
                if 1 in v.agents or len(candidates)!=1 or not loop(v,2) or v.agents[next(a for a in p if a!=2)]!='delta':errors.add('collector_before_core')
            if 11 in pp:
                a=next(a for a in p if a!=11)
                cores=[b for b in v.agents if native_loop(b,1) and b!=a and b not in roles]
                if xid is not None or not native_loop(a,2) or roles[0] is None or a in roles or len(cores)!=1 or {1,2}&v.agents.keys():errors.add('intermediate_before_ready')
                else:
                    if coreid is not None and coreid!=cores[0]:errors.add('wrong_core_successor')
                    coreid=cores[0]
            if 3 in pp and (xid is None or coreid is None or roles[0] is None or not loop(v,3) or v.agents[next(a for a in p if a!=3)]!='delta'):errors.add('source_before_intermediate_receipt')
            if 4 in pp:
                carriers=[a for a in v.agents if native_loop(a,4) and a not in roles and a!=coreid and a!=receiptid]
                if 3 in v.agents or xid is None or not carriers or not loop(v,4) or v.agents[next(a for a in p if a!=4)]!='delta':errors.add('release_before_source_carrier')
            if 16 in pp:
                a=next(a for a in p if a!=16)
                if recid is not None or xid is None or not native_loop(a,4) or a in roles or a==coreid or roles[1] is not None or roles[2] is None or {3,4}&v.agents.keys():errors.add('receipt_receiver_before_release')
            if 5 in pp and (receiptid is None or recid is None or coreid is None or not all(roles[:3]) or not loop(v,5) or v.agents[next(a for a in p if a!=5)]!='delta'):errors.add('authorization_before_receipt')
            if pp&{19,*DOCKS}:errors.add('passive_anchor_active')
        hit=next((p for p in pairs if 26 in p),None)
        if hit:
            final={coreid,*roles,receiptid};p=next(a for a in hit if a!=26)
            if not (p==coreid and None not in final and len(final)==6 and xid is not None and recid is not None and set(v.agents)==final|{19,*DOCKS,26} and pairs==[hit] and all(v.agents.get(d)=='delta' and all((d,k) not in v.wires for k in (0,2)) for d in (19,*DOCKS)) and all((26,k) not in v.wires for k in (1,2))):errors.add('next_input_before_complete_boundary')
        if not errors:
            stage=(11 if hit else 10 if receiptid is not None and 5 not in v.agents else 9 if receiptid is not None else 8 if recid is not None else 7 if any(16 in p for p in pairs) else 6 if roles[2] is not None else 5 if xid is not None and 3 not in v.agents else 4 if xid is not None else 3 if any(11 in p for p in pairs) else 2 if roles[0] is not None else 1 if any(native_loop(a,1) for a in v.agents) else 0)
            if (stage,v.tick)>(best['stage'],best['tick']):best.update(stage=stage,tick=v.tick,pairs=trace,state=v.state())
        if errors:label='unsafe_prefix';reasons.update(errors);out=Counter({label:1})
        elif hit:label='strict';out=Counter({label:1})
        elif not pairs:label='terminal_reject';out=Counter({label:1})
        elif not v.fuel:label='fuel_bound';out=Counter({label:1})
        else:
            label=None;out=Counter()
            for p in pairs:
                if {v.agents[a] for a in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=clone(v);aa=dict(anc);mask=0
                for a in p:mask|=aa.pop(a,0)
                if 16 in p:mask|=32
                w.rewrite(*p)
                for a in set(w.agents)-set(v.agents):aa[a]=mask
                out.update(visit(w,aa,next((a for a in p if a!=11),None) if 11 in p else xid,next((a for a in p if a!=16),None) if 16 in p else recid,receiptid,coreid,trace+[p]))
        if label:examples.setdefault(label,dict(pairs=trace,state=v.state(),errors=sorted(errors),core=coreid,roles=roles,receipt=receiptid,intermediate=xid,received=recid))
        if not literal:memo[key]=out
        return out
    counts=visit(u,{i:1<<(i-1) for i in range(1,6)},None,None,None,None,[])
    return dict(counts=dict(counts),states=states,peak=peak,reasons=dict(reasons),examples=examples,initial=initial,best=best)

def connected(kinds,edges):
    seen={1};adj={a:set() for a in kinds}
    for a,b in edges:adj[a[0]].add(b[0]);adj[b[0]].add(a[0])
    todo=[1]
    while todo:
        for b in adj[todo.pop()]-seen:seen.add(b);todo.append(b)
    return len(seen)==len(kinds)

def cross(a,b):return (a[0] in PREP)!=(b[0] in PREP)
def key(k,e):return tuple(sorted(k.items())),e

def layouts(extra=False):
    seen=set()
    for p,d in product(P_HELP,D_HELP):
        dead={p,d};k={a:t for a,t in BASE.agents.items() if a not in dead}
        ports=sorted(a for e in EDGES for a,b in (e,e[::-1]) if a[0] not in dead and b[0] in dead)
        kept=[e for e in EDGES if all(a[0] not in dead for a in e)]
        # Extra cut can be anywhere in the retained packet, not only a neighbor.
        for edge in ([e for e in kept if e[0][0]!=e[1][0] and all(a[0] in P_HELP+D_HELP+(6,11,16) for a in e)] if extra else [None]):
            cutports=sorted(ports+list(edge or ()));left=[e for e in kept if e!=edge]
            for joins in matchings(cutports,False):
                if not any(cross(a,b) for a,b in joins):continue
                es=norm(left+list(joins));kk=key(k,es)
                if kk in seen or not connected(k,es):continue
                seen.add(kk);yield k,es,(p,d),edge

def candidates(sample=12000,seed=7901):
    seen=set()
    # exhaustive direct cross-rematching and every single retained helper type flip.
    for k,e,dead,edge in layouts():
        for flip in [None]+[a for a in P_HELP+D_HELP if a in k]:
            kk=dict(k)
            if flip:kk[flip]='delta' if kk[flip]=='gamma' else 'gamma'
            z=key(kk,e)
            if z not in seen:seen.add(z);yield 'direct',kk,e,dead,edge,flip
    # Extra-cut layout family, deterministic uniform sample of labeled layouts,
    # plus randomized type reassignment of 0..3 retained helper agents.
    all_layouts=list(layouts(True));rng=random.Random(seed);n=0
    while n<sample:
        k,e,dead,edge=rng.choice(all_layouts);kk=dict(k);flips=tuple(sorted(rng.sample([a for a in P_HELP+D_HELP if a in k],rng.randrange(4))))
        for a in flips:kk[a]='delta' if kk[a]=='gamma' else 'gamma'
        z=key(kk,e)
        if z in seen:continue
        seen.add(z);n+=1;yield 'extra_sample',kk,e,dead,edge,flips

def run(sample=12000):
    cal=audit(base());print('cal',cal['counts'],cal['states'],cal['reasons'],flush=True);assert cal['counts']=={'strict':400},cal
    summaries={};rows=[];witnesses=[];best=None
    for family,k,e,dead,edge,flip in candidates(sample):
        a=audit(build(k,e));row=dict(family=family,kinds=k,edges=e,deleted=dead,extra_edge=edge,flips=flip,counts=a['counts'],states=a['states'],reasons=a['reasons'],progress=a['best']['stage'],safe_tick=a['best']['tick']);rows.append(row)
        if best is None or (row['progress'],row['safe_tick'])>(best['row']['progress'],best['row']['safe_tick']):best=dict(row=row,audit=a)
        s=summaries.setdefault(family,Counter());s.update(a['counts']);s['configurations']+=1;s['states']+=a['states']
        if a['counts'].get('strict'):witnesses.append(dict(row=row,audit=a));print('POSITIVE',row,flush=True)
        if len(rows)%4000==0:print(len(rows),summaries,flush=True)
    print(summaries,flush=True)
    cuts=[audit(build(BASE.agents,[e for j,e in enumerate(EDGES) if i!=j])) for i in range(len(EDGES))]
    baseline=[parent_audit(n) for n in (1,2,4,8,16)]
    result=dict(calibration=cal,literal_calibration=audit(base(),literal=True)['counts'],calibration_cuts=cuts,baseline=baseline,search=dict(summaries=summaries,rows=rows,witnesses=witnesses,seed=7901,extra_layouts=sum(1 for _ in layouts(True)),direct_layouts=sum(1 for _ in layouts()),sample=sample,best=best,progress=dict(Counter(r['progress'] for r in rows))))
    (ROOT/'g079_results.json').write_text(json.dumps(result,separators=(',',':'))+'\n');return result
if __name__=='__main__':run()
