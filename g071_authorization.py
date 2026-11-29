"""Five persistent gamma roles. Receipt creation precedes final authorization.
All graph mutations during execution use the inherited native kernel.
"""
from collections import Counter
from pathlib import Path
import json
from genesis_kernel import Universe,digest
from g064_recurrence import native_step,verify_mapping
from g066_exchange import loop,induced
from g070_readiness import world as old_world
ROLES=('core','readiness','source','release','authorization')
ROOT=Path(__file__).resolve().parent

def world(n,cut=None,control=None):
    base,r=old_world(n);u=Universe(capacity=20*n+20,fuel=20*n+10)
    for a,k in base.agents.items():assert u.new_agent(k)==a
    edges=list(r['edges']);stages=r['stages'];auth=u.new_agent('gamma');r['authorization']=auth
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    def remove(p):
        i=next(i for i,e in enumerate(edges) if p in e);a,b=edges.pop(i);return b if a==p else a
    link(auth,1,auth,2)
    for i,s in enumerate(stages):
        t=u.new_agent('delta');c=u.new_agent('gamma');s.update(auth_token=t,auth_collector=c)
        f,g=s['finish'];a=remove((f,1));edges.append((a,(c,1)))
        if i+1<n:
            b=remove((g,2));edges.append((b,(c,2)))
        link(g,2,t,0);link(t,1,c,0)
        if i==0:link(auth,0,f,1)
        else:link(stages[i-1]['auth_token'],2,f,1)
    if control=='prewired_receipt':
        f,g=stages[0]['finish'];a=remove((f,2));b=remove((g,1));edges.append((a,b))
    elif control=='authorization_bypass':
        c=stages[0]['auth_collector'];a=remove((c,1));b=remove((c,2));edges.append((a,b))
    elif control=='receipt_bypass':
        f,g=stages[0]['finish'];a=remove((f,1));b=remove((g,2));edges.append((a,b))
    elif control is not None:raise ValueError(control)
    r['edges']=edges
    for j,(a,b) in enumerate(edges):
        if j!=cut:u.connect(a,b)
    return u,r

def endpoints(s):
    return [(s['token'],0),(s['collector'],2),(s['ready_collector'],1),(s['outcollector'],1),(s['finish'][0],1)] if s else [None]*5

def audit(n,cut=None,control=None,limit=50000,literal=False):
    u,r=world(n,cut,control);initial=u.state();original=set(u.agents);memo={};examples={};peak=len(original);steps=set();visits=0
    ref,rr=world(1);refids=[rr[k] for k in ROLES];target=induced(ref,refids)
    stages=r['stages']
    def visit(u,hist,outputs,violations,receipts,boundaries,log):
        nonlocal peak,visits
        visits+=1;peak=max(peak,len(u.agents));vv=set(violations);pairs=u.active_pairs()
        def ready(k,i):return i<len(hist[k]) and loop(u,hist[k][i])
        def outready(i):return i<len(outputs) and loop(u,outputs[i])
        def gone(*ids):return all(a not in u.agents for a in ids)
        def receipt(s):a,b=s['receipt'];return u.wires.get((a,1))==(b,1)
        for i,s in enumerate(stages):
            if receipt(s)!=(i in receipts):vv.add((i,'receipt_without_native_provenance_or_lost'))
        for p in pairs:
            pp=set(p)
            for i,s in enumerate(stages):
                def flag(v):vv.add((i,v))
                def match(k,j,t):return ready(k,j) and pp=={t,hist[k][j]}
                if s['token'] in pp:
                    if not match(0,i,s['token']) or not all(ready(k,i) for k in range(1,5)):flag('input_before_all_ready')
                    if i and (i-1 not in boundaries or i-1 not in receipts):flag('input_before_prior_completion')
                if s['ready_token'] in pp:
                    if not match(1,i,s['ready_token']) or not ready(0,i+1) or not gone(s['collector']):flag('readiness_before_core_restored')
                if s['source_token'] in pp:
                    if not match(2,i,s['source_token']) or not ready(0,i+1) or not ready(1,i+1) or not gone(s['ready_token'],s['ready_collector']):flag('source_before_readiness_restored')
                if s['gate_token'] in pp:
                    if not match(3,i,s['gate_token']) or not outready(i) or not gone(s['outcollector']):flag('release_before_output_prepared')
                if s['receiver'] in pp:
                    if not outready(i) or pp!={s['receiver'],outputs[i]} or not ready(3,i+1) or not gone(s['gate_token'],s['gate_collector']):flag('receiver_before_release_restored')
                if pp==set(s['finish']):
                    if not all(ready(k,i+1) for k in range(4)) or not gone(s['receiver'],s['receipt_collector']):flag('receipt_before_all_restored')
                    if receipt(s):flag('receipt_preexisting')
                if s['auth_token'] in pp:
                    if not match(4,i,s['auth_token']) or not all(ready(k,i+1) for k in range(4)) or i not in receipts or not gone(*s['finish'],s['receipt_collector']):flag('authorization_before_native_receipt')
        violations=tuple(sorted(vv));key=(digest(u.state()),hist,outputs,violations,receipts,boundaries)
        if not literal and key in memo:return memo[key]
        if (visits if literal else len(memo))>=limit:return Counter(node_bound=1)
        out=Counter()
        if not pairs:
            steps.add(u.tick);outside=set();good=True
            for s in stages:
                a,b=s['receipt'];outside.update((a,b));good &= u.agents.get(a)=='gamma' and u.agents.get(b)=='delta' and receipt(s) and all((x,p) not in u.wires for x in (a,b) for p in (0,2))
            rest=set(u.agents)-outside
            good &= all(len(h)==n+1 for h in hist) and len(outputs)==n and rest=={h[-1] for h in hist} and len(rest)==5 and not(rest&original) and all(loop(u,a) and (a,0) not in u.wires for a in rest)
            good &= verify_mapping(target,induced(u,rest),dict(zip(refids,[h[-1] for h in hist])))
            label='strict' if good and not violations and len(receipts)==len(boundaries)==n else 'terminal_only' if good else 'terminal_reject'
            out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),violations=violations,histories=dict(zip(ROLES,hist)),outputs=outputs,receipts=receipts,boundaries=boundaries))
        elif not u.fuel:out['fuel_bound']=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                hh=[list(h) for h in hist];oo=list(outputs);pp=set(p)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    for s in stages:
                        for k,t in enumerate(('token','ready_token','receiver','gate_token','auth_token')):
                            if s[t] in pp:hh[k].append(u.next_id+3)
                        if s['source_token'] in pp:oo.append(u.next_id+3)
                v=Universe.from_state(u.state());ev=native_step(v,p);after=set(violations);recs=set(receipts);bounds=set(boundaries)
                for i,s in enumerate(stages):
                    a,b=s['receipt'];new=v.wires.get((a,1))==(b,1)
                    if new and not receipt(s):
                        if pp==set(s['finish']) and i not in recs:recs.add(i)
                        else:after.add((i,'receipt_wrong_rewrite'))
                    if i not in bounds and all(i+1<len(h) and loop(v,h[i+1]) for h in hh) and s['auth_collector'] not in v.agents:
                        ids=[h[i+1] for h in hh];prev=[h[i] for h in hh];t=stages[i+1] if i+1<n else None
                        if not verify_mapping(target,induced(v,ids),dict(zip(refids,ids))) or original.intersection(ids) or set(prev)&set(v.agents) or any(v.wires.get((a,0))!=b for a,b in zip(ids,endpoints(t))):after.add((i,'bad_restored_module_boundary'))
                        if i not in recs or not new:after.add((i,'missing_native_receipt_at_boundary'))
                        bounds.add(i)
                out.update(visit(v,tuple(tuple(h) for h in hh),tuple(oo),tuple(sorted(after)),tuple(sorted(recs)),tuple(sorted(bounds)),log+[ev]))
        if not literal:memo[key]=out
        return out
    counts=visit(u,tuple((r[k],) for k in ROLES),(),(),(),(),[])
    return dict(n=n,cut=cut,control=control,initial=initial,roles=r,counts=dict(counts),states=len(memo),visits=visits,peak=peak,steps=sorted(steps),examples=examples)

def experiment():
    data=dict(baseline=[audit(n) for n in (1,2,3,4,8,16)],cuts=[audit(2,cut=i) for i in range(len(world(2)[1]['edges']))],controls=[audit(2,control=c) for c in ('prewired_receipt','authorization_bypass','receipt_bypass')])
    (ROOT/'g071_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for x in data['baseline']+data['controls']:print(x['n'],x['control'],x['counts'],x['states'],x['peak'],x['steps'],flush=True)
    print('cuts',len(data['cuts']),sum((Counter(a['counts']) for a in data['cuts']),Counter()),[(a['cut'],a['counts']) for a in data['cuts'] if 'strict' in a['counts']])
if __name__=='__main__':experiment()
