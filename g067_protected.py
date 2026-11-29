"""G-067: continuation-bearing, causally gated material exchange. Native kernel only after initialization."""
import json
from pathlib import Path
from collections import Counter
from functools import lru_cache
from genesis_kernel import Universe,digest
from g064_recurrence import native_step, mapping
from g066_exchange import loop, induced
ROOT=Path(__file__).resolve().parent

def world(n, cut=None, bypass=False):
    u=Universe(capacity=24*n+8,fuel=12*n+4); edges=[]
    def new(s='gamma'):return u.new_agent(s)
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    def gate():return (new(),new())
    core=new();link(core,1,core,2); stages=[]
    for i in range(n):
        t=new('delta'); c=new(); a,b=gate(); x=new(); y=new('delta'); z=new(); d,e=gate(); rec=new(); f,g=gate(); m=new(); k=new('delta'); l=new(); h=new('delta')
        # Core commutation's first gamma is an INTERNAL collector signal.
        link(t,1,c,0);link(t,2,a,1);link(c,1,a,0);link(c,2,b,0)
        # Readiness gate simultaneously enables output source and routes core continuation.
        link(a,2,x,0);link(b,1,y,0);link(b,2,f,1)
        # Independent native-born loop-coded output with a second cleanup gate.
        link(x,1,x,2);link(y,1,z,0);link(y,2,d,1);link(z,1,d,0);link(z,2,e,0)
        link(d,2,l,1);link(e,1,h,1);link(e,2,rec,0)
        # Receipt arms final gate; final gate also leaves independent receipt record.
        link(rec,1,f,0);link(rec,2,g,0);link(f,2,m,1);link(g,1,k,1)
        stages.append(dict(token=t,collector=c,ready=[a,b],source=[x,y],outcollector=z,release=[d,e],receiver=rec,finish=[f,g],receipt=[m,k],release_record=[l,h]))
    link(core,0,stages[0]['token'],0)
    for i in range(n-1):link(stages[i]['finish'][1],2,stages[i+1]['token'],0)
    if bypass is True:
        # Bypass readiness gate on CORE continuation only, keep output source controlled.
        # Rewire before initialization: token aux2 directly to next token principal.
        # Leaves readiness gate's spare branch open, final gate still records receipt.
        s=stages[0]; a,b=s['ready'];f,g=s['finish'];t=s['token'];t2=stages[1]['token']
        remove={frozenset(((t,2),(a,1))),frozenset(((b,2),(f,1))),frozenset(((g,2),(t2,0)))}
        edges=[(p,q) for p,q in edges if frozenset((p,q)) not in remove];link(t,2,t2,0)
    if bypass=='receipt':
        s=stages[0];b=s['ready'][1];f,g=s['finish'];t2=stages[1]['token']
        remove={frozenset(((b,2),(f,1))),frozenset(((g,2),(t2,0)))}
        edges=[(p,q) for p,q in edges if frozenset((p,q)) not in remove];link(b,2,t2,0)
    if bypass=='output':
        s=stages[0];y=s['source'][1];d,e=s['release'];rec=s['receiver']
        remove={frozenset(((y,2),(d,1))),frozenset(((e,2),(rec,0)))}
        edges=[(p,q) for p,q in edges if frozenset((p,q)) not in remove];link(y,2,rec,0)
    for i,(p,q) in enumerate(edges):
        if i!=cut:u.connect(p,q)
    return u,dict(core=core,stages=stages,edges=edges)

def audit(n,cut=None,bypass=False,limit=150000):
    u,r=world(n,cut,bypass); initial=u.state();original=set(u.agents);memo={};examples={};peak=len(u.agents);bounds=Counter();steps=set()
    # Flags: (stage, event) conditions checked before the rewrite, plus exact core identity.
    def visit(u,cores,outputs,violations,log):
        nonlocal peak
        peak=max(peak,len(u.agents))
        # Audit enabled-pair boundaries, not merely the time a scheduler selects them.
        vv=set(violations)
        for pair in u.active_pairs():
            pp=set(pair)
            for i,s in enumerate(r['stages']):
                if s['token'] in pp:
                    a=next(x for x in pair if x!=s['token'])
                    if i>=len(cores) or a!=cores[i] or not loop(u,a):vv.add((i,'input_enabled_before_ready'))
                    if i and u.wires.get((r['stages'][i-1]['receipt'][0],1))!=(r['stages'][i-1]['receipt'][1],1):vv.add((i,'input_enabled_before_receipt'))
                if pp==set(s['ready']) and (i+1>=len(cores) or not loop(u,cores[i+1]) or s['collector'] in u.agents):vv.add((i,'ready_enabled_before_cleanup'))
                if pp==set(s['source']) and (i+1>=len(cores) or not loop(u,cores[i+1]) or any(x in u.agents for x in s['ready'])):vv.add((i,'source_enabled_before_ready'))
                if pp==set(s['release']) and (i>=len(outputs) or not loop(u,outputs[i]) or s['outcollector'] in u.agents):vv.add((i,'release_enabled_before_cleanup'))
                if s['receiver'] in pp:
                    a=next(x for x in pair if x!=s['receiver'])
                    if i>=len(outputs) or a!=outputs[i] or not loop(u,a) or any(x in u.agents for x in s['release']):vv.add((i,'receiver_enabled_before_release'))
                if pp==set(s['finish']) and (s['receiver'] in u.agents or i+1>=len(cores) or not loop(u,cores[i+1])):vv.add((i,'finish_enabled_before_receipt_or_ready'))
        violations=tuple(sorted(vv));key=(digest(u.state()),cores,outputs,violations)
        if key in memo:return memo[key]
        if len(memo)>=limit:return Counter(node_bound=1)
        out=Counter();pairs=u.active_pairs()
        if not pairs:
            steps.add(u.tick); outside=set(); good=True
            for s in r['stages']:
                for a,b in (s['receipt'],s['release_record']):
                    outside.update((a,b));good &= u.agents.get(a)=='gamma' and u.agents.get(b)=='delta' and u.wires.get((a,1))==(b,1) and all((v,p) not in u.wires for v in (a,b) for p in (0,2))
            rest=set(u.agents)-outside
            good &= len(rest)==1 and len(cores)==n+1 and len(outputs)==n and bool(rest) and rest=={cores[-1]} and cores[-1] not in original
            m=None
            if good:
                v=next(iter(rest));good &= loop(u,v) and (v,0) not in u.wires
                temp=Universe();g=temp.new_agent('gamma');temp.connect((g,1),(g,2));m=mapping(temp,induced(u,rest));good &= m is not None
            label='strict' if good and not violations else 'terminal_only' if good else 'terminal_reject'
            out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),violations=list(violations),core_lineage=list(cores),output_lineage=list(outputs),mapping=m))
        elif u.fuel<=0:out['fuel_bound']+=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                cc=list(cores);oo=list(outputs);vv=set(violations); pp=set(p)
                for i,s in enumerate(r['stages']):
                    def mark(e):vv.add((i,e))
                    if s['token'] in pp:
                        a=next(x for x in p if x!=s['token'])
                        if i>=len(cc) or a!=cc[i] or not loop(u,a):mark('input_before_core_ready')
                        if i and u.wires.get((r['stages'][i-1]['receipt'][0],1))!=(r['stages'][i-1]['receipt'][1],1):mark('input_before_receipt')
                        if u.agents.get(a)=='gamma' and u.agents.get(s['token'])=='delta':cc.append(u.next_id+3)
                        else:mark('invalid_input')
                    if pp==set(s['ready']):
                        if i+1>=len(cc) or not loop(u,cc[i+1]) or s['collector'] in u.agents:mark('ready_before_cleanup')
                    if pp==set(s['source']):
                        if i+1>=len(cc) or not loop(u,cc[i+1]) or any(x in u.agents for x in s['ready']):mark('source_before_ready')
                        oo.append(u.next_id+3)
                    if pp==set(s['release']):
                        if i>=len(oo) or not loop(u,oo[i]) or s['outcollector'] in u.agents:mark('release_before_output_clean')
                    if s['receiver'] in pp:
                        a=next(x for x in p if x!=s['receiver'])
                        if i>=len(oo) or a!=oo[i] or not loop(u,a) or any(x in u.agents for x in s['release']):mark('bad_output_receipt')
                    if pp==set(s['finish']):
                        if s['receiver'] in u.agents or i+1>=len(cc) or not loop(u,cc[i+1]):mark('finish_before_receipt_or_ready')
                v=Universe.from_state(u.state());ev=native_step(v,p)
                out.update(visit(v,tuple(cc),tuple(oo),tuple(sorted(vv)),log+[ev]))
        memo[key]=out;return out
    counts=visit(u,(r['core'],),(),(),[])
    return dict(n=n,cut=cut,bypass=bypass,initial=initial,roles=r,counts=dict(counts),states=len(memo),peak=peak,terminal_steps=sorted(steps),examples=examples)

def experiment():
    data=dict(baseline=[audit(n) for n in (1,2,3,4,8,16)],cuts=[audit(2,cut=i) for i in range(len(world(2)[1]['edges']))],bypass=audit(2,bypass=True),isolated_bypasses=[audit(2,bypass=b) for b in ('receipt','output')])
    (ROOT/'g067_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for a in data['baseline']+[data['bypass']]+data['isolated_bypasses']:print(a['n'],a['bypass'],a['counts'],a['states'],a['peak'],a['terminal_steps'])
    print('cut counts',sum((Counter(a['counts']) for a in data['cuts']),Counter()),len(data['cuts']))
if __name__=='__main__':experiment()
