"""G-017: input-site renewal versus reusable communication under original IC laws.

The harness supplies each input through a selected free principal port. This is
an EXTERNAL intervention, deliberately not called autonomy or self-repair.
Subsequent computation is restricted to the six original rewrite laws.

The tested source-choice policy is fixed in advance: choose the most distant
connected free gamma principal from the permanent delta receiver (tie break by
node ID). The choice depends only on geometry, not on expected receiver output.
"""
from __future__ import annotations
import argparse
import json
import random
from collections import deque
from pathlib import Path
from genesis_kernel import Universe, ARITY, canonical, digest
from g016_port import relay_base, token

RECEIVER = (5,1)
SYMBOLS = ('gamma','delta','epsilon')


def distances(u: Universe, origin: int) -> dict[int,int]:
    """Undirected graph distance along existing wires, ignoring port IDs."""
    if origin not in u.agents: return {}
    found={origin:0}; queue=deque([origin])
    while queue:
        n=queue.popleft()
        for p in range(ARITY[u.agents[n]]+1):
            endpoint=u.wires.get((n,p))
            if endpoint is None: continue
            m=endpoint[0]
            if m not in found:
                found[m]=found[n]+1;queue.append(m)
    return found


def gamma_inputs(u: Universe, receiver=RECEIVER) -> list[tuple[int,int]]:
    """All viable free gamma principals still connected to receiver agent."""
    d=distances(u,receiver[0])
    return [(n,d[n]) for n,s in u.agents.items()
            if s=='gamma' and n in d and (n,0) not in u.wires]


def select_source(u: Universe, receiver=RECEIVER):
    eligible=gamma_inputs(u,receiver)
    return min(eligible,key=lambda row:(-row[1],row[0])) if eligible else None


def is_terminal_locked(u:Universe, receiver=RECEIVER)->bool:
    peer=u.wires.get(receiver)
    return (receiver[0] in u.agents and receiver[1]>0 and peer is not None and
            peer[1]==0 and u.wires.get(peer)==receiver)


def run_protocol(*, pulses=16, material='delta', capacity=512, fuel=1000,
                 scheduler='min', schedule_seed=0, trace=False, initial=None,
                 receiver=RECEIVER):
    """One never-reset universe, selected input port, then native rewrites.

    This is a resource-pulsed controlled experiment, not a standalone agent.
    The external input is explicit, counted, and NEVER confused with a rewrite.
    """
    if pulses<0 or capacity<5 or fuel<1 or material not in SYMBOLS:
        raise ValueError('Invalid protocol parameters')
    if scheduler not in ('min','max','random'):
        raise ValueError('Bad native scheduler')
    u=Universe.from_state(initial) if initial is not None else relay_base(4)
    u.capacity=capacity
    u.fuel=fuel
    u.validate()
    rows=[];events=[];rng=random.Random(schedule_seed)
    pristine_state=u.state()
    starting=digest(pristine_state)
    for epoch in range(pulses):
        selected=select_source(u,receiver)
        if selected is None:
            rows.append({'round':epoch+1,'stop':'no_connected_free_gamma_source',
                         'receiver':token(u,receiver),'state_hash':digest(u.state())})
            break
        source,dist=selected
        pre=token(u,receiver)
        pre_free=len(gamma_inputs(u,receiver))
        before=set(u.agents)
        supplied=u.new_agent(material)
        u.connect((source,0),(supplied,0));u.validate()
        events.append({'kind':'external_input','round':epoch+1,'source':source,'symbol':material,
                       'new_node':supplied,'state_hash':digest(u.state())})
        native=[];limit_hit=False
        while u.active_pairs() and u.fuel:
            pairs=u.active_pairs()
            pair=(pairs[0] if scheduler=='min' else
                  pairs[-1] if scheduler=='max' else rng.choice(pairs))
            old=set(u.agents)
            try: rule=u.rewrite(*pair)
            except RuntimeError as exc:
                if 'capacity' in str(exc) or 'slots' in str(exc):
                    limit_hit=True;break
                raise
            event={'kind':'native_rewrite','round':epoch+1,'pair':list(pair),'rule':rule,
                   'new_nodes':sorted(set(u.agents)-old),'state_hash':digest(u.state())}
            events.append(event);native.append(event)
        post=token(u,receiver)
        after_free=len(gamma_inputs(u,receiver))
        row={'round':epoch+1,'input':material,'source_distance':dist,
             'source_consumed':source not in u.agents,'supplied_node_consumed':supplied not in u.agents,
             'free_gamma_before':pre_free,'free_gamma_after':after_free,
             'native_rewrites':len(native),'native_rules':[e['rule'] for e in native],
             'new_agents_from_native':sum(len(e['new_nodes']) for e in native),
             'receiver_before':pre,'receiver_after':post,
             'receiver_changed':pre!=post,'terminal_locked':is_terminal_locked(u,receiver),
             'receiver_survives':receiver[0] in u.agents,
             'agent_count':len(u.agents),'active_pairs':len(u.active_pairs()),
             'state_hash':digest(u.state()),'stop':'capacity_limited' if limit_hit else 'quiescent'}
        rows.append(row)
        events.append({'kind':'end_round','round':epoch+1,'receiver_token':post,
                       'state_hash':digest(u.state())})
        if limit_hit:break
    summary={'input':material,'requested_pulses':pulses,'completed_pulses':sum('input' in r for r in rows),
             'total_native_rewrites':sum(r.get('native_rewrites',0) for r in rows),
             'receiver_changes':sum(r.get('receiver_changed',False) for r in rows),
             'receiver_survives':receiver[0] in u.agents,
             'terminal_locked':is_terminal_locked(u,receiver),
             'free_gamma_final':len(gamma_inputs(u,receiver)),
             'initial_state_hash':starting,'final_state_hash':digest(u.state()),
             'final_receiver':token(u,receiver),'final_agent_count':len(u.agents),
             'fuel_remaining':u.fuel,'status':rows[-1]['stop'] if rows else 'no_pulses',
             'scheduler':scheduler}
    output={'parameters':{'pulses':pulses,'material':material,'capacity':capacity,'fuel':fuel,
                          'scheduler':scheduler,'schedule_seed':schedule_seed},
            'summary':summary,'rounds':rows}
    if trace:
        output['initial_state']=pristine_state
        output['final_state']=u.state();output['events']=events
    return output


def _relay_with_budget(capacity,fuel):
    u=relay_base(4);u.capacity=capacity;u.fuel=fuel;return u


def sham_protocol(*,epochs=16,capacity=512,fuel=1000):
    u=_relay_with_budget(capacity,fuel)
    starting=digest(u.state())
    steps=0
    for _ in range(epochs):
        while u.active_pairs() and u.fuel:
            u.step();steps+=1
    return {'epochs':epochs,'native_rewrites':steps,'input_sites_initial':len(gamma_inputs(_relay_with_budget(capacity,fuel))),
            'input_sites_final':len(gamma_inputs(u)),'receiver':token(u,RECEIVER),
            'initial_hash':starting,'final_hash':digest(u.state())}


def panel(pulses=16):
    return {'delta_min':run_protocol(pulses=pulses),
            'delta_max':run_protocol(pulses=pulses,scheduler='max'),
            'epsilon':run_protocol(pulses=pulses,material='epsilon'),
            'gamma':run_protocol(pulses=pulses,material='gamma'),
            'no_input':sham_protocol(epochs=pulses)}


def check_absorbing_lemma():
    """Test all six native pair kinds elsewhere in a graph with a locked output.

    General proof is in G-017 report. This is a small regression checker, not an
    exhaustive theorem prover over every possible interaction net.
    """
    pairs=(('gamma','gamma'),('gamma','delta'),('gamma','epsilon'),
           ('delta','delta'),('delta','epsilon'),('epsilon','epsilon'))
    results=[]
    for terminal in SYMBOLS:
        for sa,sb in pairs:
            u=Universe(capacity=64,fuel=20)
            r=u.new_agent('delta');t=u.new_agent(terminal)
            u.connect((r,1),(t,0))
            a=u.new_agent(sa);b=u.new_agent(sb);u.connect((a,0),(b,0))
            # Couple the active pair's auxiliary to the locked terminal's aux
            # wherever possible; it still must not alter the locked port.
            if ARITY[terminal]>0 and ARITY[sa]>0:
                u.connect((t,1),(a,1))
            before=token(u,(r,1))
            rule=u.rewrite(a,b)
            after=token(u,(r,1))
            if after!=before or r not in u.agents or t not in u.agents:
                raise AssertionError('Locked terminal was changed')
            results.append({'terminal':terminal,'rule':rule,'unchanged':True})
    return {'tested':len(results),'passed':len(results),'cases':results}


def write_reports(folder='.',pulses=16):
    root=Path(folder)
    result=panel(pulses)
    (root/'g017_panel.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    long=run_protocol(pulses=32,capacity=512,trace=True)
    (root/'g017_32_pulses.json').write_text(json.dumps(long,sort_keys=True,indent=2)+'\n')
    lemma=check_absorbing_lemma()
    (root/'g017_lemma.json').write_text(json.dumps(lemma,sort_keys=True,indent=2)+'\n')
    return {'panel':{k:(v['summary'] if k!='no_input' else v) for k,v in result.items()},
            'long':long['summary'],'lemma':{'tested':lemma['tested'],'passed':lemma['passed']}}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('command',choices=('screen','verify-lemma'))
    a.add_argument('--pulses',type=int,default=16);a.add_argument('--output',default='g017_extra.json')
    args=a.parse_args()
    if args.command=='verify-lemma':print(canonical(check_absorbing_lemma()))
    else:
        data=panel(args.pulses);Path(args.output).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
        print(canonical({k:(v['summary'] if k!='no_input' else v) for k,v in data.items()}))
