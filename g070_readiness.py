"""G-070: fourth regenerated role, and explicitly weaker record-free economy control.
Only initialization constructs graphs. All execution is the immutable native kernel.
"""
from pathlib import Path
from collections import Counter
import json
from itertools import permutations
from genesis_kernel import Universe,digest
from g064_recurrence import native_step,verify_mapping
from g066_exchange import loop,induced
ROOT=Path(__file__).resolve().parent
ROLES=('core','readiness','source','release')

def world(n,cut=None,bypass=None,record=True,compact=None):
    if n<1:raise ValueError('positive stage count required')
    u=Universe(capacity=20*n+16,fuel=20*n+10);edges=[];stages=[]
    def new(s='gamma'):return u.new_agent(s)
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    ids={k:new() for k in ROLES}
    for a in ids.values():link(a,1,a,2)
    for i in range(n):
        t=new('delta');c=new();h=new('delta');j=new();y=new('delta');z=new();e=new('delta');w=new();rec=new('delta');rc=new()
        link(t,1,c,0);link(c,1,h,0);link(h,1,j,0);link(j,2,y,0)
        link(y,1,z,0);link(z,2,e,0);link(e,1,w,0);link(w,1,y,2);link(w,2,rec,0);link(rec,1,rc,0)
        s=dict(token=t,collector=c,ready_token=h,ready_collector=j,source_token=y,outcollector=z,gate_token=e,gate_collector=w,receiver=rec,receipt_collector=rc)
        if record:
            f,g,m,k=new(),new(),new(),new('delta');link(t,2,f,1);link(rc,1,f,0);link(rc,2,g,0);link(f,2,m,1);link(g,1,k,1)
            s.update(finish=[f,g],receipt=[m,k])
        else:
            link(t,2,rc,1);s.update(finish=[],receipt=[])
        stages.append(s)
    def endpoints(s):return [(s['token'],0),(s['collector'],2),(s['ready_collector'],1),(s['outcollector'],1)]
    for a,p in zip(ids.values(),endpoints(stages[0])):link(a,0,*p)
    for i in range(n-1):
        s,t=stages[i:i+2];link(s['finish'][1] if record else s['receipt_collector'],2,t['token'],0)
        link(s['ready_token'],2,t['collector'],2);link(s['receiver'],2,t['ready_collector'],1);link(s['gate_token'],2,t['outcollector'],1)
    def remove(p):
        i=next(i for i,(a,b) in enumerate(edges) if p in (a,b));a,b=edges.pop(i);return b if a==p else a
    def bypass_pair(p,q):
        a,b=remove(p),remove(q);edges.append((a,b))
    if compact is not None:
        if n!=2 or record or bypass:raise ValueError('compact probe requires two record-free stages')
        # Fixed architecture: try every ordered placement of the four required
        # endpoints on the final collector, with the remaining pair either free
        # or prewired. No new gate pair is allowed in this local economy screen.
        i,j,prewire=compact;s=stages[0];a=remove((s['receipt_collector'],1));b=remove((s['receipt_collector'],2))
        m,k=new(),new('delta');s['receipt']=[m,k];ends=[a,b,(m,1),(k,1)]
        link(s['receipt_collector'],1,*ends[i]);link(s['receipt_collector'],2,*ends[j])
        left=[ends[x] for x in range(4) if x not in (i,j)]
        if prewire:edges.append(tuple(left))
    if bypass=='readiness':bypass_pair((stages[0]['ready_collector'],1),(stages[0]['ready_collector'],2))
    if bypass=='release':bypass_pair((stages[0]['gate_collector'],1),(stages[0]['gate_collector'],2))
    if bypass=='receipt':
        if n<2:raise ValueError('two stages required')
        s=stages[0];bypass_pair((s['finish'][0],1),(s['finish'][1],2)) if record else bypass_pair((s['receipt_collector'],1),(s['receipt_collector'],2))
    for i,(a,b) in enumerate(edges):
        if i!=cut:u.connect(a,b)
    return u,dict(**ids,stages=stages,edges=edges,record=record,compact=compact)

def audit(n,cut=None,bypass=None,record=True,limit=100000,compact=None):
    u,r=world(n,cut,bypass,record,compact);initial=u.state();original=set(u.agents);memo={};examples={};peak=len(u.agents);steps=set()
    ref,rr=world(1);target=induced(ref,[rr[k] for k in ROLES]);refids=[rr[k] for k in ROLES]
    # Role histories follow only native commutation births. Outputs are transient.
    def visit(u,hist,outputs,violations,log):
        nonlocal peak
        peak=max(peak,len(u.agents));vv=set(violations);pairs=u.active_pairs()
        def ready(k,i):return i<len(hist[k]) and loop(u,hist[k][i])
        def outready(i):return i<len(outputs) and loop(u,outputs[i])
        def gone(*ids):return all(a not in u.agents for a in ids)
        for i,s in enumerate(r['stages']):
            if s['receipt'] and u.wires.get((s['receipt'][0],1))==(s['receipt'][1],1) and not gone(s['receiver'],s['receipt_collector'],*s['finish']):vv.add((i,'premature_receipt_record'))
        for p in pairs:
            pp=set(p)
            for i,s in enumerate(r['stages']):
                def flag(v):vv.add((i,v))
                def match(k,j,t):return ready(k,j) and pp=={t,hist[k][j]}
                if s['token'] in pp:
                    if not match(0,i,s['token']) or not all(ready(k,i) for k in range(1,4)):flag('input_before_all_ready')
                    if i:
                        prev=r['stages'][i-1]
                        if prev['receipt'] and u.wires.get((prev['receipt'][0],1))!=(prev['receipt'][1],1):flag('input_before_receipt')
                        if not gone(prev['receiver'],prev['receipt_collector'],*prev['finish']):flag('input_before_prior_completion')
                if s['ready_token'] in pp:
                    if not match(1,i,s['ready_token']) or not ready(0,i+1) or not gone(s['collector']):flag('readiness_before_core_restored')
                if s['source_token'] in pp:
                    if not match(2,i,s['source_token']) or not ready(0,i+1) or not ready(1,i+1) or not gone(s['ready_token'],s['ready_collector']):flag('source_before_readiness_restored')
                if s['gate_token'] in pp:
                    if not match(3,i,s['gate_token']) or not outready(i) or not gone(s['outcollector']):flag('release_before_output_prepared')
                if s['receiver'] in pp:
                    if not outready(i) or pp!={s['receiver'],outputs[i]} or not ready(3,i+1) or not gone(s['gate_token'],s['gate_collector']):flag('receiver_before_release_restored')
                if record and pp==set(s['finish']):
                    if not all(ready(k,i+1) for k in range(4)) or not gone(s['receiver'],s['receipt_collector']):flag('finish_before_all_restored')
        violations=tuple(sorted(vv));key=(digest(u.state()),hist,outputs,violations)
        if key in memo:return memo[key]
        if len(memo)>=limit:return Counter(node_bound=1)
        out=Counter()
        if not pairs:
            steps.add(u.tick);outside=set();good=True
            for s in r['stages']:
                if s['receipt']:
                    a,b=s['receipt'];outside.update((a,b));good &= u.agents.get(a)=='gamma' and u.agents.get(b)=='delta' and u.wires.get((a,1))==(b,1) and all((x,p) not in u.wires for x in (a,b) for p in (0,2))
            rest=set(u.agents)-outside
            good &= all(len(h)==n+1 for h in hist) and len(outputs)==n and rest=={h[-1] for h in hist} and len(rest)==4 and not(rest&original) and all(loop(u,a) and (a,0) not in u.wires for a in rest)
            good &= verify_mapping(target,induced(u,rest),dict(zip(refids,[h[-1] for h in hist])))
            label='strict' if good and not violations else 'terminal_only' if good else 'terminal_reject'
            out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),violations=violations,histories=dict(zip(ROLES,hist)),outputs=outputs))
        elif not u.fuel:out['fuel_bound']=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                hh=[list(h) for h in hist];oo=list(outputs);pp=set(p)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    for s in r['stages']:
                        for k,t in enumerate(('token','ready_token','receiver','gate_token')):
                            if s[t] in pp:hh[k].append(u.next_id+3)
                        if s['source_token'] in pp:oo.append(u.next_id+3)
                v=Universe.from_state(u.state());ev=native_step(v,p);after=set(violations)
                for i,s in enumerate(r['stages']):
                    end=pp==set(s['finish']) if record else s['receipt_collector'] in pp
                    # In the record-free variant the collector may be consumed before
                    # the internal delta annihilation: boundary is the first moment
                    # both cleanup interactions have completed, tested below.
                    if not record:
                        if not all(i+1<len(h) for h in hh):continue
                        end=(not all(loop(u,h[i+1]) for h in hh) or s['receipt_collector'] in u.agents) and all(loop(v,h[i+1]) for h in hh) and s['receipt_collector'] not in v.agents
                    if end:
                        if any(i+1>=len(h) for h in hh):after.add((i,'missing_restored_module'));continue
                        ids=[h[i+1] for h in hh];prev=[h[i] for h in hh];t=r['stages'][i+1] if i+1<n else None
                        ports=[(t['token'],0),(t['collector'],2),(t['ready_collector'],1),(t['outcollector'],1)] if t else [None]*4
                        if not verify_mapping(target,induced(v,ids),dict(zip(refids,ids))) or original.intersection(ids) or set(prev)&set(v.agents) or any(v.wires.get((a,0))!=b for a,b in zip(ids,ports)):after.add((i,'bad_restored_module_boundary'))
                        if s['receipt'] and v.wires.get((s['receipt'][0],1))!=(s['receipt'][1],1):after.add((i,'missing_receipt_at_boundary'))
                out.update(visit(v,tuple(tuple(h) for h in hh),tuple(oo),tuple(sorted(after)),log+[ev]))
        memo[key]=out;return out
    counts=visit(u,tuple((r[k],) for k in ROLES),(),(),[])
    return dict(n=n,cut=cut,bypass=bypass,record=record,compact=compact,initial=initial,roles=r,counts=dict(counts),states=len(memo),peak=peak,steps=sorted(steps),examples=examples)

def experiment():
    data=dict(baseline=[audit(n) for n in (1,2,3,4,8,16)],economy=[audit(n,record=False) for n in (1,2,3,4,8,16)],cuts=[audit(2,cut=i) for i in range(len(world(2)[1]['edges']))],bypasses=[audit(2,bypass=b) for b in ('readiness','receipt','release')],compact=[audit(2,record=False,compact=(i,j,p)) for i,j in permutations(range(4),2) for p in (False,True)])
    (ROOT/'g070_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for x in data['baseline']+data['economy']+data['bypasses']:print(x['n'],x['record'],x['bypass'],x['counts'],x['states'],x['peak'],x['steps'])
    print('compact',len(data['compact']),sum((Counter(a['counts']) for a in data['compact']),Counter()))
    print('cuts',len(data['cuts']),sum((Counter(a['counts']) for a in data['cuts']),Counter()))
if __name__=='__main__':experiment()
