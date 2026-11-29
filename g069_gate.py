"""G-069: replace the output-release gate by a regenerative gamma loop.
No runtime graph writes except Universe.rewrite. Audits enabledness, role mappings,
and exact boundary connections. The release event is observed, not persistently logged;
receipt marker wiring is preserved.
"""
from pathlib import Path
from collections import Counter
import json
from genesis_kernel import Universe,digest
from g064_recurrence import native_step,verify_mapping
from g066_exchange import loop,induced
ROOT=Path(__file__).resolve().parent

def world(n,cut=None,bypass=None):
    if n<1:raise ValueError('n must be positive')
    u=Universe(capacity=20*n+16,fuel=17*n+10);edges=[];stages=[]
    def new(s='gamma'):return u.new_agent(s)
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    core,source,gate=new(),new(),new()
    for a in (core,source,gate):link(a,1,a,2)
    for i in range(n):
        t=new('delta');c=new();a,b=new(),new();y=new('delta');z=new();e=new('delta');w=new();rec=new('delta');rc=new();f,g=new(),new();m=new();k=new('delta')
        link(t,1,c,0);link(t,2,a,1);link(c,1,a,0);link(c,2,b,0)
        link(b,1,y,0);link(b,2,f,1)
        link(y,1,z,0);link(z,2,e,0)
        # Release gate's activation connects its principal (z.1) to e.0.
        # e.1 is a collector whose auxiliaries carry the two release endpoints.
        link(e,1,w,0);link(w,1,y,2);link(w,2,rec,0)
        link(rec,1,rc,0);link(rc,1,f,0);link(rc,2,g,0)
        link(f,2,m,1);link(g,1,k,1)
        stages.append(dict(token=t,collector=c,ready=[a,b],source_token=y,outcollector=z,gate_token=e,gate_collector=w,receiver=rec,receipt_collector=rc,finish=[f,g],receipt=[m,k]))
    link(core,0,stages[0]['token'],0);link(source,0,stages[0]['ready'][0],2);link(gate,0,stages[0]['outcollector'],1)
    for i in range(n-1):
        s,t=stages[i],stages[i+1]
        link(s['finish'][1],2,t['token'],0);link(s['receiver'],2,t['ready'][0],2);link(s['gate_token'],2,t['outcollector'],1)
    def remove(p,q):edges.remove(next((a,b) for a,b in edges if {a,b}=={p,q}))
    if bypass=='release':
        s=stages[0];p=(s['gate_collector'],1);q=(s['source_token'],2);r=(s['gate_collector'],2);v=(s['receiver'],0)
        remove(p,q);remove(r,v);edges.append((q,v))
    if bypass=='receipt':
        if n<2:raise ValueError('receipt bypass requires two stages')
        s=stages[0];p=(s['ready'][1],2);q=(s['finish'][0],1);r=(s['finish'][1],2);v=(stages[1]['token'],0)
        remove(p,q);remove(r,v);edges.append((p,v))
    for j,(a,b) in enumerate(edges):
        if j!=cut:u.connect(a,b)
    return u,dict(core=core,source=source,gate=gate,stages=stages,edges=edges)

def audit(n,cut=None,bypass=None,limit=100000):
    u,r=world(n,cut,bypass);initial=u.state();original=set(u.agents);memo={};examples={};peak=len(u.agents);steps=set()
    target=induced(u,{r['core'],r['source'],r['gate']})
    # Target is explicitly three independent gamma loops. In cut worlds the
    # initial target may be damaged, so use the intact reference instead.
    ref,rr=world(1);target=induced(ref,{rr['core'],rr['source'],rr['gate']})
    def visit(u,cores,sources,gates,outputs,violations,log):
        nonlocal peak
        peak=max(peak,len(u.agents));vv=set(violations);pairs=u.active_pairs()
        for p in pairs:
            pp=set(p)
            for i,s in enumerate(r['stages']):
                def flag(v):vv.add((i,v))
                def ready(role,j):return j<len(role) and loop(u,role[j])
                def matches(role,j,t):return ready(role,j) and pp=={t,role[j]}
                def gone(ids):return all(a not in u.agents for a in ids)
                if s['token'] in pp:
                    if not matches(cores,i,s['token']):flag('input_before_core_ready')
                    if not ready(sources,i) or not ready(gates,i):flag('input_before_support_ready')
                    if i and u.wires.get((r['stages'][i-1]['receipt'][0],1))!=(r['stages'][i-1]['receipt'][1],1):flag('input_before_receipt')
                if pp==set(s['ready']) and (not ready(cores,i+1) or not gone([s['collector']])):flag('readiness_before_cleanup')
                if s['source_token'] in pp:
                    if not matches(sources,i,s['source_token']) or not ready(cores,i+1) or not gone(s['ready']):flag('source_before_ready')
                if s['gate_token'] in pp:
                    if not matches(gates,i,s['gate_token']) or not ready(outputs,i) or not gone([s['outcollector']]):flag('gate_before_output_ready')
                if s['receiver'] in pp:
                    if not matches(outputs,i,s['receiver']) or not ready(gates,i+1) or not gone([s['gate_token'],s['gate_collector']]):flag('receiver_before_gate_ready')
                if pp==set(s['finish']) and (not all(ready(role,i+1) for role in (cores,sources,gates)) or not gone([s['receipt_collector'],s['receiver']])):flag('finish_before_all_restored')
        violations=tuple(sorted(vv));key=(digest(u.state()),cores,sources,gates,outputs,violations)
        if key in memo:return memo[key]
        if len(memo)>=limit:return Counter(node_bound=1)
        out=Counter()
        if not pairs:
            steps.add(u.tick);outside=set();good=True
            for s in r['stages']:
                a,b=s['receipt'];outside.update((a,b));good &= u.agents.get(a)=='gamma' and u.agents.get(b)=='delta' and u.wires.get((a,1))==(b,1) and all((x,p) not in u.wires for x in (a,b) for p in (0,2))
            rest=set(u.agents)-outside
            good &= len(cores)==len(sources)==len(gates)==n+1 and len(outputs)==n and rest=={cores[-1],sources[-1],gates[-1]} and len(rest)==3 and not(rest&original) and all(loop(u,a) and (a,0) not in u.wires for a in rest)
            good &= verify_mapping(target,induced(u,rest),{rr['core']:cores[-1],rr['source']:sources[-1],rr['gate']:gates[-1]})
            label='strict' if good and not violations else 'terminal_only' if good else 'terminal_reject'
            out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),violations=violations,cores=cores,sources=sources,gates=gates,outputs=outputs))
        elif not u.fuel:out['fuel_bound']=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                cc=list(cores);ss=list(sources);gg=list(gates);oo=list(outputs);pp=set(p)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    for s in r['stages']:
                        if s['token'] in pp:cc.append(u.next_id+3)
                        if s['source_token'] in pp:oo.append(u.next_id+3)
                        if s['gate_token'] in pp:gg.append(u.next_id+3)
                        if s['receiver'] in pp:ss.append(u.next_id+3)
                v=Universe.from_state(u.state());ev=native_step(v,p);after=set(violations)
                for i,s in enumerate(r['stages']):
                    if pp==set(s['finish']):
                        if any(i+1>=len(role) for role in (cc,ss,gg)):after.add((i,'missing_restored_module'))
                        else:
                            ids=[cc[i+1],ss[i+1],gg[i+1]];prev=[cc[i],ss[i],gg[i]]
                            next_stage=r['stages'][i+1] if i+1<n else None
                            ports=[(next_stage['token'],0),(next_stage['ready'][0],2),(next_stage['outcollector'],1)] if next_stage else [None]*3
                            if not verify_mapping(target,induced(v,ids),dict(zip((rr['core'],rr['source'],rr['gate']),ids))) or original.intersection(ids) or set(prev)&set(v.agents) or any(v.wires.get((a,0))!=b for a,b in zip(ids,ports)):after.add((i,'bad_restored_module_boundary'))
                            if v.wires.get((s['receipt'][0],1))!=(s['receipt'][1],1):after.add((i,'missing_receipt_at_boundary'))
                out.update(visit(v,tuple(cc),tuple(ss),tuple(gg),tuple(oo),tuple(sorted(after)),log+[ev]))
        memo[key]=out;return out
    counts=visit(u,(r['core'],),(r['source'],),(r['gate'],),(),(),[])
    return dict(n=n,cut=cut,bypass=bypass,initial=initial,roles=r,counts=dict(counts),states=len(memo),peak=peak,steps=sorted(steps),examples=examples)

def experiment():
    data=dict(baseline=[audit(n) for n in (1,2,3,4,8,16)],cuts=[audit(2,cut=i) for i in range(len(world(2)[1]['edges']))],bypasses=[audit(2,bypass=b) for b in ('receipt','release')])
    (ROOT/'g069_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for x in data['baseline']+data['bypasses']:print(x['n'],x['bypass'],x['counts'],x['states'],x['peak'],x['steps'])
    print('cuts',len(data['cuts']),sum((Counter(a['counts']) for a in data['cuts']),Counter()))
if __name__=='__main__':experiment()
