"""G-041 bounded mechanism screen: anchored renewal candidates.

Scientific scope: a surviving delta root whose auxiliary-1 is a fixed
port-protocol pointer, a gamma entry gate, a gamma/delta bridge C, 0-2 extra
helpers. Search all labeled partial matchings of the remaining ports; the
three-agent fixed packet from G-040 is identical in both input branches.

A positive root pointer after one contact must reach an *auxiliary* on a
NATIVELY-CREATED gamma/delta agent whose principal is free. This is a
necessary (not sufficient) condition for recursive gate renewal.
"""
from __future__ import annotations
import argparse
import itertools
import json
from collections import Counter
from genesis_kernel import Universe, digest
from g025_codec import pairings
from g040_cascade import external_packet
from g036_selector import drain
SYMS=('gamma','delta')

def motif(bridge='delta',extra=(),shape=()):
    u=Universe(capacity=1024,fuel=400)
    root=u.new_agent('delta');gate=u.new_agent('gamma');c=u.new_agent(bridge)
    u.connect((gate,1),(c,0));u.connect((root,1),(c,1))
    helpers=[u.new_agent(t) for t in extra]
    free_ports=[(root,2),(gate,2),(c,2)] + [(n,j) for n in helpers for j in range(3)]
    for a,b in shape:u.connect(free_ports[a],free_ports[b])
    u.validate()
    return u,{'root':root,'gate':gate,'bridge':c,'helpers':helpers}

def evaluate(bridge,extra,shape,*,horizon=80,trace=False):
    base,r=motif(bridge,extra,shape)
    if base.active_pairs(): return {'premature':True}
    results={}
    for sym in SYMS:
        u=Universe.from_state(base.state())
        external_packet(u,r['gate'],sym)
        contacted=u.state()
        try:drain(u,horizon=horizon)
        except (RuntimeError,AssertionError, ValueError):return {'invalid':True,'input':sym}
        if u.active_pairs():return {'invalid':True,'input':sym}
        root=r['root']
        if root not in u.agents:return {'lost_root':True,'input':sym}
        ptr=u.wires.get((root,1));out=u.wires.get((root,2))
        ptyp=u.agents.get(ptr[0]) if ptr else None
        # Host packet agents all precede cutoff; later IDs are native-born.
        pcreated=ptr is not None and ptr[0] >= contacted['next_id']
        pointer=(ptr is not None and ptr[1] in (1,2)
                 and ptyp in SYMS and (ptr[0],0) not in u.wires)
        results[sym]={'pointer':pointer,'native_created_pointer':pointer and pcreated,
                      'ptr':ptr,'ptr_type':ptyp,'root2':out,
                      'native_rewrites':u.tick-contacted['tick'],
                      'nodes_after':len(u.agents),'created_total':u.next_id-contacted['next_id'],
                      'free_principal_count':sum((n,0) not in u.wires for n in u.agents),
                      'final_hash':digest(u.state())}
        if trace:results[sym]['final_state']=u.state()
    return {'branches':results}

def screen(max_helpers=2,examples=10):
    counts=Counter();hits=[];near=[]
    for bridge in SYMS:
      for h in range(max_helpers+1):
       for extra in itertools.product(SYMS,repeat=h):
        for shape in pairings(3+3*h):
         counts['enumerated']+=1
         result=evaluate(bridge,extra,shape)
         if 'premature' in result:
             counts['precontact_active_skipped']+=1;continue
         if 'branches' not in result:
             counts['invalid']+=1;continue
         counts['both_quiescent_root_survives']+=1
         gs=result['branches']['gamma'];ds=result['branches']['delta']
         num=sum(x['pointer'] for x in (gs,ds));num_native=sum(x['native_created_pointer'] for x in (gs,ds))
         counts[f'{num}_of_2_pointer_after_contact']+=1
         counts[f'{num_native}_of_2_NATIVE_pointer_after_contact']+=1
         if num==2:
             counts['two_branch_dock_candidate']+=1
             if len(near)<examples:near.append({'bridge':bridge,'helpers':extra,'shape':shape,'branches':result['branches']})
         if num_native==2:
             counts['both_native_created_rearmed']+=1
             if len(hits)<examples:hits.append({'bridge':bridge,'helpers':extra,'shape':shape,'branches':result['branches']})
    return {'scope':'one anchored delta root; root.aux1--bridge.aux1; bridge.principal--gamma_gate.aux1; all partial matchings of remaining root.aux2 gate.aux2 bridge.aux2 and 0..2 extra gamma/delta helpers; G-040 fixed 3-agent external packet',
            'max_helpers':max_helpers,'counts':dict(counts), 'witnesses_native_two_branch':hits, 'near_two_branch':near}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--helpers',type=int,default=2)
    ap.add_argument('--output');args=ap.parse_args()
    x=screen(args.helpers)
    print(json.dumps(x['counts'],indent=2)); print('first positive',x['witnesses_native_two_branch'][:1]);print('near',x['near_two_branch'][:1])
    if args.output:
        with open(args.output,'w') as f:json.dump(x,f,indent=2)
