"""G-076: boundary-preserving synthesis within a fixed G-074 event lineage.
All changes occur before native execution. Invalid prefixes are pruned, never
counted as completed schedules. Full exact labeled state plus events is memoized.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
from genesis_kernel import Universe,digest
from g064_recurrence import matchings,verify_mapping,native_step
from g066_exchange import loop,induced
from g074_gated import world as parent_world, endpoints,receipt
ROOT=Path(__file__).resolve().parent
TRIGGERS=('t','d','a','y','e','rec','rc','at')
ROLE_BIRTH={'core':('t',3),'collector':('d',2),'source':('rec',3),'release':('e',3),'authorization':('at',3)}
HELPERS=('h','j','z','w','g','b')

def patches():
    u,r=parent_world(1,True);s=r['stages'][0]
    for keys in combinations(HELPERS,2):
        dead={s[k] for k in keys}
        ports=sorted(p for e in r['edges'] for p,q in (e,e[::-1]) if p[0] not in dead and q[0] in dead)
        for joins in matchings(ports,True):
            yield dict(remove=keys,join=joins)

def maximal_matchings(ports):
    if len(ports)%2:
        for i in range(len(ports)):
            yield from matchings(ports[:i]+ports[i+1:],False)
    else:yield from matchings(ports,False)

def expanded_patches():
    """Delete two helpers and one neighboring retained non-loop wire; enumerate every maximum-cardinality rematching. Deduplicate by labeled graph."""
    u,r=parent_world(1,True);s=r['stages'][0];seen=set()
    def key(p):
        v,_=world(patch=p);return (tuple(p['remove']),tuple(sorted((a,b) for a,b in v.wires.items() if a<b)))
    for p in patches():seen.add(key(p))
    for keys in combinations(HELPERS,2):
        dead={s[k] for k in keys}
        ports=sorted(p for e in r['edges'] for p,q in (e,e[::-1]) if p[0] not in dead and q[0] in dead)
        neighbors={p[0] for p in ports}
        for edge in r['edges']:
            if edge[0][0]==edge[1][0] or any(p[0] in dead for p in edge) or not any(p[0] in neighbors for p in edge):continue
            for joins in maximal_matchings(sorted(ports+list(edge))):
                p=dict(remove=keys,extra_edge=edge,join=joins);k=key(p)
                if k in seen:continue
                seen.add(k);yield p

def world(n=1,patch=None,control=None,cut=None):
    u,r=parent_world(n,True,control=control,cut=cut)
    if patch is None:return u,r
    assert n==1 and control is None and cut is None
    dead={r['stages'][0][k] for k in patch['remove']}
    state=u.state();state['agents']=[a for a in state['agents'] if a[0] not in dead]
    removed_edge=frozenset(map(tuple,patch.get('extra_edge',())))
    state['wires']=[e for e in state['wires'] if all(p[0] not in dead for p in e) and frozenset(map(tuple,e))!=removed_edge]+[[list(p) for p in e] for e in patch['join']]
    v=Universe.from_state(state);r['edges']=[tuple(map(tuple,e)) for e in state['wires']]
    return v,r

def audit(n=1,patch=None,control=None,cut=None,limit=2000,literal=False):
    start,r=world(n,patch,control,cut);ss=r['stages'];roles=r['roles'];ids=r['ids'];initial=set(start.agents)
    target=induced(parent_world(n,True)[0],list(ids.values()))
    memo={};visits=0;peak=len(initial);examples={};steps=set();reason_counts=Counter()
    def visit(u,events,receipts,bounds,trace):
        nonlocal visits,peak
        ev=dict(events);rr=dict(receipts);bb=set(bounds);pairs=u.active_pairs()
        key=(tuple(sorted(u.agents.items())),tuple(sorted((a,b) for a,b in u.wires.items() if a<b)),u.next_id,u.tick,u.fuel,events,receipts,bounds)
        if not literal and key in memo:return memo[key]
        if visits>=limit:return Counter(node_bound=1)
        visits+=1;peak=max(peak,len(u.agents))
        def born(i,k,off=3):return ev.get((i,k),-100)+off
        def role(i,k):return ids[k] if not i else born(i-1,*ROLE_BIRTH[k])
        def restored(i,k):return loop(u,role(i+1,k))
        def gone(*a):return not set(a)&u.agents.keys()
        errors=set()
        def req(ok,i,why):
            if not ok:errors.add((i,why))
        for i,s in enumerate(ss):
            req(receipt(u,s['m'])==rr.get(i),i,'receipt_provenance_or_persistence')
            for p in pairs:
                pp=set(p)
                if s['t'] in pp:req(pp=={s['t'],role(i,'core')} and all(loop(u,role(i,k)) for k in roles) and (not i or i-1 in bb),i,'input_before_boundary')
                if s['d'] in pp:req(pp=={s['d'],role(i,'collector')} and loop(u,role(i,'collector')) and restored(i,'core') and gone(s['h']),i,'collector_before_core')
                if s['a'] in pp:req(pp=={s['a'],born(i,'d')},i,'adapter_wrong_partner')
                if s['x'] in pp:req(pp=={s['x'],born(i,'a')} and loop(u,born(i,'a')) and restored(i,'core') and restored(i,'collector') and gone(s['j']),i,'external_receiver_before_ready')
                if s['y'] in pp:req(pp=={s['y'],role(i,'source')} and loop(u,role(i,'source')) and all(restored(i,k) for k in ('core','collector')) and gone(s['x']) and (i,'x') in ev,i,'source_before_ready')
                if s['e'] in pp:req(pp=={s['e'],role(i,'release')} and loop(u,role(i,'release')) and loop(u,born(i,'y')) and gone(s['z']),i,'release_before_ready')
                if s['rec'] in pp:req(pp=={s['rec'],born(i,'y')} and loop(u,born(i,'y')) and restored(i,'release') and gone(s['w']),i,'receipt_receiver_before_release')
                if s['rc'] in pp:req(pp=={s['rc'],born(i,'rec',2)} and gone(s['rec']),i,'receipt_trigger_wrong_partner')
                if s['at'] in pp:req(pp=={s['at'],role(i,'authorization')} and loop(u,role(i,'authorization')) and all(restored(i,k) for k in roles[:-1]) and i in rr and gone(s['g']),i,'authorization_before_receipt')
        if errors:
            for _,why in errors:reason_counts[why]+=1
            examples.setdefault('unsafe_prefix',dict(pairs=trace,errors=sorted(errors),state=u.state(),enabled=pairs));counts=Counter(unsafe_prefix=1)
        elif not pairs:
            steps.add(u.tick);final=[role(n,k) for k in roles];outside={s['m'] for s in ss}|set(rr.values())
            good=(len(rr)==n and len(bb)==n and all((i,k) in ev for i in range(n) for k in TRIGGERS+('x',)) and set(u.agents)==outside|set(final) and not set(final)&initial and all(loop(u,a) and (a,0) not in u.wires for a in final) and verify_mapping(target,induced(u,final),dict(zip(ids.values(),final))))
            label='strict' if good else 'terminal_reject';counts=Counter({label:1});examples.setdefault(label,dict(pairs=trace,state=u.state(),events=events,receipts=receipts,bounds=bounds,final=final))
        elif not u.fuel:counts=Counter(fuel_bound=1)
        else:
            counts=Counter()
            for p in pairs:
                mixed={u.agents[a] for a in p}=={'gamma','delta'}
                if mixed and len(u.agents)+2>u.capacity:counts['capacity_bound']+=1;continue
                ee=dict(ev);pp=set(p)
                for i,s in enumerate(ss):
                    if mixed:
                        for k in TRIGGERS:
                            if s[k] in pp:ee[i,k]=u.next_id
                    if s['x'] in pp:ee[i,'x']=u.tick+1
                v=Universe(capacity=u.capacity,fuel=u.fuel,agents=u.agents.copy(),wires=u.wires.copy(),next_id=u.next_id,tick=u.tick);v.rewrite(*p)
                newrr=dict(rr);newbb=set(bb);bad=[]
                def newrole(i,k):
                    trig,off=ROLE_BIRTH[k];return ee.get((i,trig),-100)+off
                for i,s in enumerate(ss):
                    new=receipt(v,s['m']);old=receipt(u,s['m']);base=ee.get((i,'rc'),-100)
                    if new is not None and new!=old:
                        if new==base+3 and pp=={base,base+1} and new not in initial and i not in newrr:newrr[i]=new
                        else:bad.append((i,'wrong_receipt_birth'))
                    # Do not mistake absence of a deleted collector for actual authorization completion.
                    if i not in newbb and (i,'at') in ee and s['b'] not in v.agents and all(loop(v,newrole(i,k)) for k in roles):
                        newids=[newrole(i,k) for k in roles];nexts=ss[i+1] if i+1<n else None
                        if i not in newrr or (i,'x') not in ee or any(a in v.agents for a in [role(i,k) for k in roles]) or not verify_mapping(target,induced(v,newids),dict(zip(ids.values(),newids))) or any(v.wires.get((a,0))!=b for a,b in zip(newids,endpoints(nexts,True))):bad.append((i,'bad_boundary'))
                        newbb.add(i)
                if bad:
                    counts['unsafe_prefix']+=1
                    for _,why in bad:reason_counts[why]+=1
                    examples.setdefault('unsafe_prefix',dict(pairs=trace+[p],errors=bad,state=v.state(),enabled=v.active_pairs()))
                else:counts.update(visit(v,tuple(sorted(ee.items())),tuple(sorted(newrr.items())),tuple(sorted(newbb)),trace+[p]))
        if not literal:memo[key]=counts
        return counts
    counts=visit(start,(),(),(),[])
    return dict(n=n,patch=patch,control=control,cut=cut,counts=dict(counts),states=visits,peak=peak,steps=sorted(steps),reasons=dict(reason_counts),examples=examples,initial=start.state())

def experiment():
    baseline=[audit(n) for n in (1,2,4,8,16)]
    print('baseline',[(a['n'],a['counts'],a['states']) for a in baseline],flush=True)
    rows=[]
    for p in patches():
        a=audit(patch=p,limit=2000);rows.append(a)
    print('screen',len(rows),sum((Counter(a['counts']) for a in rows),Counter()),'states',sum(a['states'] for a in rows),flush=True)
    positives=[a for a in rows if a['counts'].get('strict',0)]
    print('positive',len(positives),[(a['patch'],a['counts']) for a in positives],flush=True)
    controls=[audit(2,control=c) for c in ('release_bypass','continuation_bypass','swap_anchors')]
    cuts=[audit(1,cut=i) for i in range(len(parent_world(1,True)[1]['edges']))]
    print('controls',[(a['control'],a['counts'],a['reasons']) for a in controls],flush=True)
    print('cuts',len(cuts),sum((Counter(a['counts']) for a in cuts),Counter()),flush=True)
    expanded=[];expanded_witnesses=[]
    for p in expanded_patches():
        a=audit(patch=p,limit=2000)
        expanded.append({k:a[k] for k in ('patch','counts','states','steps','reasons')})
        if a['counts'].get('strict',0):expanded_witnesses.append(a)
    print('expanded',len(expanded),sum((Counter(a['counts']) for a in expanded),Counter()),'states',sum(a['states'] for a in expanded),'positives',len(expanded_witnesses),flush=True)
    data=dict(baseline=baseline,screen=rows,controls=controls,cuts=cuts,expanded=expanded,expanded_witnesses=expanded_witnesses)
    (ROOT/'g076_results.json').write_text(json.dumps(data,indent=2)+'\n')
    return data
if __name__=='__main__':experiment()
