"""G-066: material-accounted token exchange search using the immutable kernel."""
from itertools import product
from collections import Counter
from pathlib import Path
import json
from genesis_kernel import Universe, ARITY, digest
from g064_recurrence import matchings, rooted, canon, mapping, native_step
from g065_open_recurrence import free
ROOT=Path(__file__).resolve().parent

def induced(u, ids):
    ids=set(ids); v=Universe(capacity=u.capacity,fuel=u.fuel)
    v.agents={a:s for a,s in u.agents.items() if a in ids};v.next_id=u.next_id
    v.wires={a:b for a,b in u.wires.items() if a[0] in ids and b[0] in ids};v.validate();return v

def cores(n):
    for tail in product(('gamma','delta','epsilon'),repeat=n-1):
        kinds=('gamma',)+tail
        ports=[(i,p) for i,s in enumerate(kinds,1) for p in range(ARITY[s]+1) if (i,p)!=(1,0)]
        for edges in matchings(ports,True):
            u=Universe(capacity=32,fuel=24)
            for s in kinds:u.new_agent(s)
            for a,b in edges:u.connect(a,b)
            if u.active_pairs() or len(rooted(u,1)[1])!=n:continue
            yield u

def outcome(u, core, token, marker):
    if token in u.agents or marker not in u.agents or len(u.agents)!=len(core.agents)+2:return None
    p=u.wires.get((marker,1))
    if p is None or p[1]!=0 or p[0]<marker+1:return None
    o=p[0]
    if u.agents[o] not in ('gamma','delta') or any((o,i) in u.wires for i in (1,2)):return None
    if any((marker,i) in u.wires for i in (0,2)):return None
    v=induced(u,set(u.agents)-{o,marker}); m=mapping(core,v)
    if m is None:return None
    return dict(mapping=m,output=o,symbol=u.agents[o],all_core_replaced=not(set(core.agents)&set(v.agents)))

def scan(max_n=4):
    summary=[]; witnesses=[]
    for n in range(1,max_n+1):
        c=Counter();seen=set()
        for core in cores(n):
            for out in free(core):
                if out==(1,0):continue
                rows,order=rooted(core,1);key=(rows,order.index(out[0]),out[1])
                if key in seen:continue
                seen.add(key);c['boundary_cores']+=1
                for fmt in ('clean','loop'):
                    u=Universe.from_state(core.state());t=u.new_agent('delta');m=u.new_agent('gamma')
                    u.connect((1,0),(t,0));u.connect(out,(m,1))
                    if fmt=='loop':u.connect((t,1),(t,2))
                    init=u.state();trace=[];c['designs']+=1
                    for i in range(16):
                        pairs=u.active_pairs()
                        if not pairs:
                            o=outcome(u,core,t,m)
                            c['quiescent']+=1
                            if o:
                                c['exchange']+=1;c['all_replaced']+=o['all_core_replaced'];c['symbol_changed']+=o['symbol']!='delta'
                                witnesses.append(dict(core=core.state(),initial=init,terminal=u.state(),out_port=out,format=fmt,token=t,marker=m,trace=trace,**o))
                            break
                        if len(u.agents)>18:c['population_bound']+=1;break
                        p=pairs[0];u.rewrite(*p);trace.append(list(p))
                    else:c['depth_bound']+=1
        summary.append(dict(n=n,**c));print(summary[-1],flush=True)
    return dict(summary=summary,witnesses=witnesses)


# A token carries its own continuation. A gamma loop commutes with delta,
# and the two newborn deltas annihilate, leaving two gamma loops.
def continuation_world(n=1, receipt=False, cut=None):
    u=Universe(capacity=8*n+8,fuel=3*n+8)
    core=u.new_agent('gamma');tokens=[u.new_agent('delta') for _ in range(n)]
    docks=[u.new_agent('gamma') for _ in range(n)]
    markers=[];edges=[((core,1),(core,2)),((core,0),(tokens[0],0))]
    for i,t in enumerate(tokens):
        edges.append(((t,1),(docks[i],0 if receipt else 1)))
        if i+1<n:edges.append(((t,2),(tokens[i+1],0)))
        if receipt:
            m=[u.new_agent('gamma'),u.new_agent('delta')];markers.append(m)
            edges.extend([((docks[i],1),(m[0],1)),((docks[i],2),(m[1],1))])
    for i,(a,b) in enumerate(edges):
        if i!=cut:u.connect(a,b)
    return u,dict(core=core,tokens=tokens,docks=docks,markers=markers,edges=edges,receipt=receipt)

def loop(u,a):
    return u.agents.get(a)=='gamma' and u.wires.get((a,1))==(a,2)

def audit(n,receipt=False,cut=None,max_nodes=100000):
    start,r=continuation_world(n,receipt,cut);memo={};examples={};original=set(start.agents);peak=len(start.agents);terminal_steps=set()
    def visit(u,progress,early_next,early_receive,log):
        nonlocal peak
        peak=max(peak,len(u.agents))
        key=(digest(u.state()),progress,early_next,early_receive)
        if key in memo:return memo[key]
        if len(memo)>=max_nodes:return Counter({'node_bound':1})
        pairs=u.active_pairs();out=Counter()
        if not pairs:
            terminal_steps.add(u.tick)
            # final core is a lone, native-born gamma loop, and every token gone.
            outside=set(sum(r['markers'],[])) if receipt else set(r['docks'])
            good=not(set(r['tokens'])&set(u.agents)) and r['core'] not in u.agents and progress==n
            if receipt:
                good=good and not(set(r['docks'])&set(u.agents))
                for a,b in r['markers']:
                    good=good and u.agents.get(a)=='gamma' and u.agents.get(b)=='delta' and u.wires.get((a,1))==(b,1) and all((x,p) not in u.wires for x in (a,b) for p in (0,2))
            else:
                for d in r['docks']:
                    p=u.wires.get((d,1));good=good and u.agents.get(d)=='gamma' and p is not None and p[1]==0 and p[0] not in original and loop(u,p[0]) and all((d,k) not in u.wires for k in (0,2))
                    if p:outside.add(p[0])
            remaining=set(u.agents)-outside
            good=good and len(remaining)==1 and outside<=set(u.agents)
            m=None
            if good:
                a=next(iter(remaining));good=loop(u,a) and (a,0) not in u.wires and a not in original
                if good:
                    template=Universe();g=template.new_agent('gamma');template.connect((g,1),(g,2));m=mapping(template,induced(u,remaining));good=m is not None
            label=('success_early_next_and_receiver' if early_next and early_receive else 'success_early_next' if early_next else 'success_early_receiver' if early_receive else 'success_strict') if good else 'terminal_reject'
            out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),mapping=m))
        elif u.fuel==0:out['fuel_bound']+=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:
                    out['capacity_bound']+=1;continue
                k=progress;en=early_next;er=early_receive
                t=r['tokens'][k] if k<n else None
                if t in p:
                    a=next(x for x in p if x!=t)
                    en=en or not loop(u,a);k+=1
                if receipt and set(p)&set(r['docks']):
                    d=next(x for x in p if x in r['docks']);a=next(x for x in p if x!=d);er=er or not loop(u,a)
                v=Universe.from_state(u.state());ev=native_step(v,p);out.update(visit(v,k,en,er,log+[ev]))
        memo[key]=out;return out
    counts=visit(start,0,False,False,[])
    return dict(n=n,receipt=receipt,cut=cut,initial=start.state(),roles=r,counts=dict(counts),states=len(memo),peak_agents=peak,terminal_steps=sorted(terminal_steps),examples=examples)

def extended():
    data=json.loads((ROOT/'g066_results.json').read_text())
    data['continuation']=[audit(n,r) for n in (1,2,3,4,5,6,8) for r in (False,True)]
    data['cuts']=[audit(1,r,i) for r in (False,True) for i in range(len(continuation_world(1,r)[1]['edges']))]
    data['scope']='Fixed-core screen: connected dormant core 1-4 agents, gamma principal input, other free port dock, clean or loop-coded delta token, minimum-ID schedule, 16 rewrites, pre-step population threshold 18, capacity 32. Continuation tests: exact labeled-state memoized all-pair schedules; no runtime host graph edits.'
    (ROOT/'g066_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for a in data['continuation']:print(a['n'],a['receipt'],a['states'],a['counts'])
    print('cuts',[(a['receipt'],a['cut'],a['counts']) for a in data['cuts']])

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--audit-only',action='store_true');args=ap.parse_args()
    if not args.audit_only:
        result=scan();(ROOT/'g066_results.json').write_text(json.dumps(result,indent=2)+'\n')
    extended()
