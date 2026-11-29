"""G-072: nested receipt commutation; all runtime graph mutations are native rewrites."""
from collections import Counter
from pathlib import Path
import json
from genesis_kernel import Universe,digest
from g064_recurrence import native_step,verify_mapping
from g066_exchange import loop,induced
from g071_authorization import ROLES
ROOT=Path(__file__).resolve().parent

def world(n,cut=None,control=None):
    assert n>0
    u=Universe(capacity=18*n+20,fuel=24*n+10);edges=[];stages=[]
    def new(k='gamma'):return u.new_agent(k)
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    ids={k:new() for k in ROLES}
    for a in ids.values():link(a,1,a,2)
    for i in range(n):
        t=new('delta');c=new();h=new('delta');j=new();y=new('delta');z=new();e=new('delta');w=new();rec=new('delta');rc=new('delta');g=new();m=new('delta');a=new('delta');b=new()
        s=dict(token=t,collector=c,ready_token=h,ready_collector=j,source_token=y,outcollector=z,gate_token=e,gate_collector=w,receiver=rec,receipt_trigger=rc,receipt_collector=g,marker=m,auth_token=a,auth_collector=b)
        link(t,1,c,0);link(c,1,h,0);link(h,1,j,0);link(j,2,y,0);link(y,1,z,0);link(z,2,e,0);link(e,1,w,0);link(w,1,y,2);link(w,2,rec,0)
        link(rec,1,rc,0);link(rc,1,g,0);link(rc,2,m,1);link(g,2,a,0);link(a,1,b,0);link(t,2,b,1)
        stages.append(s)
    for role,p in zip(ids.values(),endpoints(stages[0])):link(role,0,*p)
    for s,t in zip(stages,stages[1:]):
        link(s['auth_collector'],2,t['token'],0);link(s['ready_token'],2,t['collector'],2);link(s['receiver'],2,t['ready_collector'],1);link(s['gate_token'],2,t['outcollector'],1);link(s['auth_token'],2,t['receipt_collector'],1)
    def remove(p):
        i=next(i for i,e in enumerate(edges) if p in e);a,b=edges.pop(i);return b if a==p else a
    if control in ('receipt_bypass','authorization_bypass'):
        assert n>=2
        s=stages[0];c=s['receipt_collector' if control=='receipt_bypass' else 'auth_collector'];edges.append((remove((c,1)),remove((c,2))))
    elif control=='swapped_receipt_anchors':
        assert n==2
        a,b=stages;pa=remove((a['receipt_trigger'],2));pb=remove((b['receipt_trigger'],2));edges.extend([((a['receipt_trigger'],2),pb),((b['receipt_trigger'],2),pa)])
    elif control and control.startswith('collector_delta:'):
        name=control.split(':',1)[1]
        assert name in ('collector','ready_collector','outcollector','gate_collector','receipt_collector','auth_collector')
        # Initialization-only symbol substitution, via a new initial Universe.
        old=u;u=Universe(capacity=old.capacity,fuel=old.fuel)
        changed=stages[0][name]
        for id,k in old.agents.items():assert u.new_agent('delta' if id==changed else k)==id
    elif control=='prewired_receipt':
        # A counterfeit loop attached to the same marker, without native birth.
        s=stages[0];remove((s['marker'],1));f=new();link(f,1,f,2);link(f,0,s['marker'],1)
    elif control is not None:raise ValueError(control)
    for i,(a,b) in enumerate(edges):
        if i!=cut:u.connect(a,b)
    return u,dict(**ids,stages=stages,edges=edges)

def endpoints(s):
    return [(s['token'],0),(s['collector'],2),(s['ready_collector'],1),(s['outcollector'],1),(s['receipt_collector'],1)] if s else [None]*5

def receipt_agent(u,s):
    p=u.wires.get((s['marker'],1))
    if p and p[1]==0 and loop(u,p[0]) and u.agents.get(s['marker'])=='delta' and all((s['marker'],i) not in u.wires for i in (0,2)):
        return p[0]
    return None

def audit(n,cut=None,control=None,limit=50000,literal=False):
    u,r=world(n,cut,control);initial=u.state();original=set(u.agents);memo={};examples={};peak=len(original);steps=set();visits=0
    ref,rr=world(1);refids=[rr[k] for k in ROLES];target=induced(ref,refids);stages=r['stages']
    def visit(u,hist,outputs,receipt_births,violations,receipts,boundaries,log):
        nonlocal peak,visits
        visits+=1;peak=max(peak,len(u.agents));vv=set(violations);pairs=u.active_pairs()
        def ready(k,i):return i<len(hist[k]) and loop(u,hist[k][i])
        def outready(i):return i<len(outputs) and loop(u,outputs[i])
        def gone(*ids):return all(a not in u.agents for a in ids)
        recmap=dict(receipts);rb=dict(receipt_births)
        for i,s in enumerate(stages):
            rec=receipt_agent(u,s)
            if rec!=recmap.get(i):vv.add((i,'receipt_without_native_provenance_or_lost'))
        for p in pairs:
            pp=set(p)
            for i,s in enumerate(stages):
                def flag(v):vv.add((i,v))
                def match(k,j,t):return ready(k,j) and pp=={t,hist[k][j]}
                if s['token'] in pp:
                    if not match(0,i,s['token']) or not all(ready(k,i) for k in range(1,5)):flag('input_before_all_ready')
                    if i and (i-1 not in boundaries or i-1 not in recmap):flag('input_before_prior_completion')
                if s['ready_token'] in pp:
                    if not match(1,i,s['ready_token']) or not ready(0,i+1) or not gone(s['collector']):flag('readiness_before_core_restored')
                if s['source_token'] in pp:
                    if not match(2,i,s['source_token']) or not ready(0,i+1) or not ready(1,i+1) or not gone(s['ready_token'],s['ready_collector']):flag('source_before_readiness_restored')
                if s['gate_token'] in pp:
                    if not match(3,i,s['gate_token']) or not outready(i) or not gone(s['outcollector']):flag('release_before_output_prepared')
                if s['receiver'] in pp:
                    if not outready(i) or pp!={s['receiver'],outputs[i]} or not ready(3,i+1) or not gone(s['gate_token'],s['gate_collector']):flag('receiver_before_release_restored')
                if s['receipt_trigger'] in pp:
                    if i+1>=len(hist[2]) or pp!={s['receipt_trigger'],hist[2][i+1]-1} or not gone(s['receiver']):flag('receipt_preparation_wrong_partner')
                if s['auth_token'] in pp:
                    if not match(4,i,s['auth_token']) or not all(ready(k,i+1) for k in range(4)) or i not in recmap or not gone(s['receiver'],s['receipt_trigger'],s['receipt_collector']):flag('authorization_before_native_receipt')
        violations=tuple(sorted(vv));key=(digest(u.state()),hist,outputs,receipt_births,violations,receipts,boundaries)
        if not literal and key in memo:return memo[key]
        if (visits if literal else len(memo))>=limit:return Counter(node_bound=1)
        out=Counter()
        if not pairs:
            steps.add(u.tick);outside=set();good=True
            for i,s in enumerate(stages):
                a=receipt_agent(u,s);outside.add(s['marker']);good &= a is not None and a not in original
                if a is not None:outside.add(a)
                good &= i in rb and a==rb.get(i,0)+3
            rest=set(u.agents)-outside
            good &= all(len(h)==n+1 for h in hist) and len(outputs)==n and rest=={h[-1] for h in hist} and len(rest)==5 and not(rest&original) and all(loop(u,a) and (a,0) not in u.wires for a in rest)
            good &= verify_mapping(target,induced(u,rest),dict(zip(refids,[h[-1] for h in hist])))
            label='strict' if good and not violations and len(receipts)==len(boundaries)==n else 'terminal_only' if good else 'terminal_reject'
            out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),violations=violations,histories=dict(zip(ROLES,hist)),outputs=outputs,receipt_births=receipt_births,receipts=receipts,boundaries=boundaries))
        elif not u.fuel:out['fuel_bound']=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                hh=[list(h) for h in hist];oo=list(outputs);bb=dict(rb);pp=set(p)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    for i,s in enumerate(stages):
                        for k,t in enumerate(('token','ready_token','receiver','gate_token','auth_token')):
                            if s[t] in pp:hh[k].append(u.next_id+3)
                        if s['source_token'] in pp:oo.append(u.next_id+3)
                        if s['receipt_trigger'] in pp:bb[i]=u.next_id
                v=Universe.from_state(u.state());ev=native_step(v,p);after=set(violations);recs=dict(recmap);bounds=set(boundaries)
                for i,s in enumerate(stages):
                    new=receipt_agent(v,s);old=receipt_agent(u,s)
                    if new is not None and new!=old:
                        if i in bb and new==bb[i]+3 and pp=={bb[i],bb[i]+1} and i not in recs and all(i+1<len(hh[k]) and loop(v,hh[k][i+1]) for k in range(4)) and new not in original:recs[i]=new
                        else:after.add((i,'receipt_wrong_rewrite'))
                    if i not in bounds and all(i+1<len(h) and loop(v,h[i+1]) for h in hh) and s['auth_collector'] not in v.agents:
                        ids=[h[i+1] for h in hh];prev=[h[i] for h in hh];t=stages[i+1] if i+1<n else None
                        if not verify_mapping(target,induced(v,ids),dict(zip(refids,ids))) or original.intersection(ids) or set(prev)&set(v.agents) or any(v.wires.get((a,0))!=b for a,b in zip(ids,endpoints(t))):after.add((i,'bad_restored_module_boundary'))
                        if i not in recs or recs[i]!=new:after.add((i,'missing_native_receipt_at_boundary'))
                        bounds.add(i)
                out.update(visit(v,tuple(tuple(h) for h in hh),tuple(oo),tuple(sorted(bb.items())),tuple(sorted(after)),tuple(sorted(recs.items())),tuple(sorted(bounds)),log+[ev]))
        if not literal:memo[key]=out
        return out
    counts=visit(u,tuple((r[k],) for k in ROLES),(),(),(),(),(),[])
    return dict(n=n,cut=cut,control=control,limit=limit,initial=initial,roles=r,counts=dict(counts),states=len(memo),visits=visits,peak=peak,steps=sorted(steps),examples=examples)

def experiment():
    data=dict(baseline=[audit(n) for n in (1,2,3,4,8,16)],cuts=[audit(2,cut=i,limit=2000) for i in range(len(world(2)[1]['edges']))],controls=[audit(2,control=c,limit=2000) for c in ('prewired_receipt','authorization_bypass','receipt_bypass','swapped_receipt_anchors')],collector_probes=[audit(1,control='collector_delta:'+k,limit=2000) for k in ('collector','ready_collector','outcollector','gate_collector','receipt_collector','auth_collector')])
    (ROOT/'g072_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for x in data['baseline']+data['controls']+data['collector_probes']:print(x['n'],x['control'],x['counts'],x['states'],x['peak'],x['steps'],flush=True)
    print('cuts',len(data['cuts']),sum((Counter(a['counts']) for a in data['cuts']),Counter()),[(a['cut'],a['counts']) for a in data['cuts'] if 'strict' in a['counts']])
if __name__=='__main__':experiment()
