"""G-025 auxiliary packet-encoding survey: transport is not decoding.

A uniform header contacts the one fixed dock gate. A payload gamma/delta,
and a fixed neutral gamma/delta helper may attach via any partial matching
of their available ports. Same *wiring* is used for both payload values.
No rewrite rule or dock contact policy is changed. All rewrites are native.
"""
from __future__ import annotations
import argparse,itertools,json,random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe
from g016_port import token
from g019_invariants import port_class
from g024_renewal import generate,free_at_dock,native_drain,DOCK,OUTSIDE

ROOT=Path(__file__).resolve().parent
SYMS=('gamma','delta')


def pairings(size):
    """All partial matchings on labeled ports, sorted shortest-first."""
    def search(remaining):
        if not remaining:
            yield ()
            return
        x=remaining[0]
        yield from search(remaining[1:])
        for k in range(1,len(remaining)):
            y=remaining[k]
            for tail in search(remaining[1:k]+remaining[k+1:]):yield ((x,y),)+tail
    return sorted(set(search(tuple(range(size)))),key=lambda y:(len(y),y))


def codec_trial(initial_world,receiver,initial_pos,payload_symbol,*,header,helper,shape):
    w=Universe.from_state(initial_world.state());pos=dict(initial_pos)
    dock=free_at_dock(w,pos)
    if len(dock)!=1:raise AssertionError('dock not unique')
    prev=token(w,(receiver,1))
    carrier=w.new_agent(header);payload=w.new_agent(payload_symbol);neutral=w.new_agent(helper)
    # The external packet's contact endpoint is at DOCK; its internal
    # molecular ports are outside, so they cannot be mistaken for inlet gates.
    pos[carrier]=DOCK;pos[payload]=OUTSIDE;pos[neutral]=OUTSIDE
    ports=((carrier,1),(carrier,2),(payload,0),(payload,1),(payload,2),
           (neutral,0),(neutral,1),(neutral,2))
    if (2,5) in shape:return None # Internal principal pair would be active before encountering gate
    for a,b in shape:w.connect(ports[a],ports[b])
    w.connect((carrier,0),(dock[0],0));w.validate()
    if token(w,(receiver,1))!=prev:raise AssertionError('direct output touch')
    touched=False;rules=[]
    def on_rewrite(pair,rule):
        nonlocal touched
        if payload in pair:touched=True
        rules.append(rule)
    try:native_drain(w,pos,horizon=90,on_rewrite=on_rewrite)
    except (RuntimeError,AssertionError) as err:return {'valid':False,'error':type(err).__name__}
    after=token(w,(receiver,1))
    return {'valid':True,'changed':prev!=after,'receiver_mutable':receiver in w.agents and
         port_class(w,receiver,1)=='mutable_auxiliary',
         'one_dock_gate':len(free_at_dock(w,pos))==1,
         'readout':after,'readout_two_port':[after,token(w,(receiver,2))],
         'payload_native_participation':touched,
         'native_rewrites':len(rules),'rules':rules}


def screen(*,max_shapes=None):
    shapes=pairings(8)
    if max_shapes is not None:shapes=shapes[:max_shapes]
    summary={'tested':0,'shapes':len(shapes),'native_readout_decoders':0,
             'both_changed_mutable':0,'both_dock_ready':0,
             'both_ready_and_payload_participation':0,
             'two_port_decoders':0,
             'best':[], 'causal_examples':[], 'errors':Counter()}
    for gate,header,helper in itertools.product(SYMS,repeat=3):
        world,receiver,pos,meta=generate(8,'alternating','gamma')
        world.agents[meta['gates'][0]]=gate
        for sh in shapes:
            if (2,5) in sh:continue
            results={s:codec_trial(world,receiver,pos,s,header=header,helper=helper,shape=sh) for s in SYMS}
            summary['tested']+=1
            if any(v is None or not v['valid'] for v in results.values()):
                summary['errors'][str(tuple('none' if v is None else v.get('error') for v in results.values()))]+=1
                continue
            both_changed=all(r['changed'] and r['receiver_mutable'] for r in results.values())
            both_ready=both_changed and all(r['one_dock_gate'] for r in results.values())
            both_causal=both_ready and all(r['payload_native_participation'] for r in results.values())
            diff=results['gamma']['readout']!=results['delta']['readout']
            if both_changed:summary['both_changed_mutable']+=1
            if both_ready:summary['both_dock_ready']+=1
            if both_causal:
                summary['both_ready_and_payload_participation']+=1
                if len(summary['causal_examples'])<6:
                    summary['causal_examples'].append({'gate':gate,'header':header,'helper':helper,
                       'shape':sh,'results':results})
            if both_causal and results['gamma']['readout_two_port']!=results['delta']['readout_two_port']:
                summary['two_port_decoders']+=1
            if both_causal and diff:
                summary['native_readout_decoders']+=1
                if len(summary['best'])<6:summary['best'].append({'gate':gate,'header':header,'helper':helper,
                  'shape':sh,'results':results})
    summary['errors']=dict(summary['errors'])
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--max-shapes',type=int);args=p.parse_args()
    out=screen(max_shapes=args.max_shapes)
    path=ROOT/'g025_codec.json';path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print({k:v for k,v in out.items() if k not in ('best','errors')},'errors',out['errors'])
