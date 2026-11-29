"""G-073: bounded local synthesis of renewable collector candidates.
Only initial graph construction and native rewrites; observer never edits a running world.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
from genesis_kernel import Universe,digest
from g064_recurrence import matchings,rooted,native_step,verify_mapping
from g066_exchange import loop,induced
from g072_economy import audit as inherited_audit
ROOT=Path(__file__).resolve().parent

def candidates(packet):
    # 1,2 persistent gamma loops; 3 initial delta; helpers 4..; inert labeled anchors.
    anchors=tuple(range(packet+3,packet+3+(2 if packet==2 else 3)))
    ports=[(2,0),(3,1),(3,2),*((a,p) for a in range(4,packet+3) for p in range(3)),*((a,1) for a in anchors)]
    for ks in product(('gamma','delta'),repeat=packet-1):
        for edges in matchings(ports,packet==2):
            if any(a[0] in anchors and b[0] in anchors for a,b in edges):continue
            if not all(any((m,1) in e for e in edges) for m in anchors):continue
            u=Universe(capacity=24,fuel=20)
            for s in ('gamma','gamma','delta',*ks,*('delta' for _ in anchors)):u.new_agent(s)
            for a,b in [((1,1),(1,2)),((2,1),(2,2)),((1,0),(3,0)),*edges]:u.connect(a,b)
            if len(rooted(u,1)[1])!=len(u.agents) or u.active_pairs()!=[(1,3)]:continue
            yield ks,u,anchors

def ready(u,m):
    p=u.wires.get((m,1))
    return p[0] if p and p[1]==0 and loop(u,p[0]) else None

def finish(u,original,anchors,packet):
    if any(u.agents.get(a)!='delta' or any((a,p) in u.wires for p in (0,2)) for a in anchors):return False
    rest=set(u.agents)-set(anchors)
    if rest&original:return False
    if packet==2:
        return len(rest)==2 and all(loop(u,a) and (a,0) not in u.wires for a in rest) and u.wires.get((anchors[0],1))==(anchors[1],1)
    return len(rest)==3 and {ready(u,m) for m in anchors}==rest

def walk(initial,anchors,packet,all_paths=True,cut=None):
    u=Universe.from_state(initial)
    if cut is not None:
        a,b=map(tuple,initial['wires'][cut]);del u.wires[a];del u.wires[b];u.validate()
    original=set(u.agents);counts=Counter();examples={};nodes=0;peak=len(original)
    # role labels: anchor 0 = core, anchor 1 = collector, anchor 2 = receipt.
    def visit(v,trace,flags):
        nonlocal nodes,peak
        nodes+=1;peak=max(peak,len(v.agents));flags=set(flags);pairs=v.active_pairs()
        if packet==3:
            a,b,r=(ready(v,m) for m in anchors)
            if r is not None and (a is None or b is None):flags.add('receipt_before_both_loops_ready')
            if r is not None and r in original:flags.add('preexisting_receipt')
            if any(2 in p for p in pairs) and a is None:flags.add('second_role_enabled_before_core_ready')
            # An active receiver attached at the same endpoint would be enabled
            # as soon as any gamma principal appears there, even if not yet loop-coded.
            peer=v.wires.get((anchors[2],1))
            if peer and peer[1]==0 and v.agents.get(peer[0])=='gamma' and (r is None or a is None or b is None):flags.add('hypothetical_active_output_premature')
        if not pairs:
            good=finish(v,original,anchors,packet)
            if good:
                label='strict_passive' if not (flags-{'hypothetical_active_output_premature'}) else 'terminal_only'
                if label=='strict_passive' and 'hypothetical_active_output_premature' not in flags:label='strict_active'
            else:label='terminal_reject'
            counts[label]+=1;examples.setdefault(label,dict(trace=trace,terminal=v.state(),flags=sorted(flags)));return
        if not v.fuel or len(v.agents)>20:
            counts['bound']+=1;return
        for p in (pairs if all_paths else pairs[:1]):
            if {v.agents[a] for a in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:counts['bound']+=1;continue
            w=Universe.from_state(v.state());ev=native_step(w,p);visit(w,trace+[ev],flags)
    visit(u,[],set());return dict(counts=dict(counts),nodes=nodes,peak=peak,examples=examples)

def active_receiver_probe(best):
    # Replace the passive receipt dock by a delta principal at initialization.
    # Stop at the first actually enabled receiver interaction; do not constrain earlier choices.
    u=Universe.from_state(best['initial']);m=best['anchors'][2]
    p=u.wires.pop((m,1));del u.wires[p];u.connect((m,0),p);u.validate()
    initial=u.state();counts=Counter();examples={}
    def visit(v,trace):
        pairs=v.active_pairs();hit=next((p for p in pairs if m in p),None)
        if hit:
            carrier=next(a for a in hit if a!=m);ready_roles=[ready(v,x) for x in best['anchors'][:2]]
            label='ready' if loop(v,carrier) and all(ready_roles) else 'premature'
            counts[label]+=1;examples.setdefault(label,dict(trace=trace,state=v.state(),enabled=list(hit),carrier_loop=loop(v,carrier),ready_roles=ready_roles));return
        if not pairs:counts['no_reception']+=1;return
        if not v.fuel or len(v.agents)>20:counts['bound']+=1;return
        for p in pairs:
            w=Universe.from_state(v.state());ev=native_step(w,p);visit(w,trace+[ev])
    visit(u,[]);return dict(initial=initial,counts=dict(counts),examples=examples)

def experiment():
    summaries=[];witnesses=[];best=None
    for packet in (2,3):
        by={}
        for ks,u,anchors in candidates(packet):
            c=by.setdefault('/'.join(ks),Counter());c['candidates']+=1;initial=u.state();original=set(u.agents)
            # deterministic screen, exact native kernel
            while u.active_pairs() and u.fuel and len(u.agents)<=20:u.rewrite(*u.active_pairs()[0])
            if u.active_pairs():c['screen_bound']+=1;continue
            c['screen_terminal']+=1
            if not finish(u,original,anchors,packet):
                if packet==2:
                    a=walk(initial,anchors,packet);c.update(a['counts']);c['audit_nodes']+=a['nodes']
                continue
            c['terminal_witnesses']+=1
            a=walk(initial,anchors,packet);c.update(a['counts']);c['audit_nodes']+=a['nodes']
            if a['counts'].get('strict_passive',0)==sum(a['counts'].values()) or a['counts'].get('strict_active',0)==sum(a['counts'].values()):
                c['all_schedules_passive']+=1
                if a['counts'].get('strict_active'):c['all_schedules_active']+=1
                if best is None:best=dict(packet=packet,helpers=ks,anchors=anchors,initial=initial,**a)
            witnesses.append(dict(packet=packet,helpers=ks,anchors=anchors,initial=initial,counts=a['counts'],nodes=a['nodes']))
        for ks,c in by.items():summaries.append(dict(packet=packet,helpers=ks,**c));print(summaries[-1],flush=True)
    cuts=[]
    if best:
        cuts=[dict(cut=i,**walk(best['initial'],best['anchors'],best['packet'],cut=i)) for i in range(len(best['initial']['wires']))]
    baseline=[{k:v for k,v in inherited_audit(n).items() if k in ('n','counts','states','steps','peak')} for n in (1,2,4,16)]
    d=dict(summaries=summaries,witnesses=witnesses,best=best,cuts=cuts,inherited_baseline=baseline,active_receiver=active_receiver_probe(best) if best else None)
    (ROOT/'g073_results.json').write_text(json.dumps(d,indent=2)+'\n')
    print('best',None if best is None else (best['helpers'],best['counts'],best['initial']['wires']));print('cuts',sum((Counter(a['counts']) for a in cuts),Counter()));print('inherited',baseline);print('active receiver',d['active_receiver']['counts'])
    return d
if __name__=='__main__':experiment()
