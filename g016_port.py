"""G-016: true native port-token delivery vs passive neighborhood readout.

Two independent experiments:
(1) a hand-constructed multi-hop, one-use gamma/epsilon wire under ONLY the
    original six rewrite rules, with source/routing-edge ablations;
(2) pre-registered strict receiver-port observations of the G-015 candidate
    family. Contact remains experimental and explicitly separate.
A port-token is the native symbol and port index at an existing endpoint,
not a hash of a graph neighborhood. Readout is passive and does not edit laws.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from genesis_kernel import Universe, ARITY, canonical, digest
from genesis_bridge import BridgeWorld, seed_141, OUTPUT

RECEIVER=(5,1)
SYMBOLS=('gamma','delta','epsilon')


def token(u: Universe, port: tuple[int,int]) -> dict:
    """Read an intrinsic port-edge state without mutating the substrate."""
    n,p=port
    if n not in u.agents or p>ARITY[u.agents[n]]:
        return {'status':'lost'}
    peer=u.wires.get(port)
    if peer is None:return {'status':'free'}
    return {'status':'linked','symbol':u.agents[peer[0]],'peer_port':peer[1]}


def relay_base(hops=4) -> Universe:
    """Gamma source + `hops-1` gamma processors + stable delta output anchor.

    At construction time only the connected aux->principal pathway exists.
    No active principal pair exists before an input is attached.
    """
    if hops<2:raise ValueError('Need source and at least one relay')
    u=Universe(capacity=128,fuel=100)
    gamma=[u.new_agent('gamma') for _ in range(hops)]
    anchor=u.new_agent('delta')
    for i in range(hops-1):u.connect((gamma[i],1),(gamma[i+1],0))
    u.connect((gamma[-1],1),(anchor,1))
    u.validate()
    return u


def relay_run(material='epsilon', *,hop_count=4,cut=None,sham=False,
              force_extra_input=False, horizon=32, trace=False):
    """Only an experimenter interface attachment differs across input arms.

    cut deletes the one specified *original graph edge*; it never edits the
    rewrite rules. sham means no initial input attached. Extra input can only
    connect to a still-present and free source principal port.
    """
    u=relay_base(hop_count)
    receiver=(hop_count+1,1)
    if cut is not None:
        if cut not in range(hop_count):raise ValueError('Invalid edge')
        a=(cut+1,1)
        b=(cut+2,0) if cut<hop_count-1 else receiver
        if u.wires.get(a)!=b:raise AssertionError('Expected link absent')
        del u.wires[a];del u.wires[b]
    original=digest(u.state())
    lineage={n:False for n in u.agents}
    events=[]; transmitted=False; native_steps=0
    if not sham:
        inp=u.new_agent(material)
        lineage[inp]=True
        # Attach the input's principal port to the source principal port,
        # which is free. No processing or output is fabricated by attachment.
        u.connect((1,0),(inp,0))
        events.append({'kind':'external_input','material':material,'node':inp})
    while native_steps<horizon and u.fuel and u.active_pairs():
        pair=u.active_pairs()[0]
        before=token(u,receiver)
        prev=set(u.agents)
        origin=any(lineage[n] for n in pair)
        rule=u.rewrite(*pair)
        for n in prev-set(u.agents):lineage.pop(n,None)
        for n in set(u.agents)-prev:lineage[n]=origin
        after=token(u,receiver)
        native_steps+=1
        if after!=before and origin:transmitted=True
        events.append({'kind':'native_rewrite','step':native_steps,'rule':rule,
                       'pair':list(pair),'output_before':before,'output_after':after,
                       'input_derived':origin})
    if force_extra_input:
        if 1 in u.agents and (1,0) not in u.wires:
            e=u.new_agent('epsilon');u.connect((1,0),(e,0))
            events.append({'kind':'second_input','connected':True})
        else:
            events.append({'kind':'second_input','connected':False})
    out={'input':None if sham else material,'hops':hop_count,'cut':cut,
         'source_initial_hash':original, 'receiver_port':list(receiver),
         'receiver_survives':receiver[0] in u.agents,
         'receiver_token':token(u,receiver),
         'native_steps':native_steps,'transmitted_resource_lineage':transmitted,
         'remaining_gamma':sum(t=='gamma' for t in u.agents.values()),
         'source_survives':1 in u.agents,'final_hash':digest(u.state())}
    if force_extra_input:out['second_input_accepted']=events[-1]['connected']
    if trace:out['events']=events;out['initial_state']=relay_base(hop_count).state();out['final_state']=u.state()
    return out


def relay_experiment():
    arms={s:relay_run(s,trace=True) for s in SYMBOLS}
    arms['no_input']=relay_run(sham=True,trace=True)
    arms['second_epsilon']=relay_run('epsilon',force_extra_input=True,trace=True)
    cuts={str(edge):relay_run('epsilon',cut=edge,trace=True) for edge in range(4)}
    positive=arms['epsilon']
    valid=(positive['receiver_token']=={'status':'linked','symbol':'epsilon','peer_port':0}
           and positive['transmitted_resource_lineage'] and positive['native_steps']>=4
           and positive['receiver_survives'] and
           all(x['receiver_token']!=positive['receiver_token'] for k,x in arms.items() if k in ('gamma','delta','no_input'))
           and all(x['receiver_token']!=positive['receiver_token'] for x in cuts.values()))
    return {'valid_one_use_channel':valid,'arms':arms,'link_ablation':cuts,
            'native_rules_modified':False,
            'limits':'externally attached input; constructed one-use relay; no autonomous encoder or reusable receiver protocol'}


def pulse_port(state, material, *,anchor=OUTPUT,supply=True,contact=True,
               events=5,rewrites_per_event=8):
    """Live native incidence changes on ONE existing receiver port.

    Critically: count ALL control port changes, not only resource-derived ones.
    Exclude direct experimental contact touching any receiver-agent port.
    """
    w=BridgeWorld.load(state)
    born=set();records=[];direct_contact=False
    if supply:
        e=w.supply(material);born.add(e['node'])
    for _ in range(events):
        if w.u.fuel<=0:break
        w.contact_enabled=bool(contact)
        ev=w.encounter()
        if ev['edge'] is not None and any(port[0]==anchor[0] for port in ev['edge']):
            direct_contact=True
        for __ in range(rewrites_per_event):
            if w.u.fuel<=0:break
            pair=w.active_pair()
            if pair is None:break
            before=token(w.u,anchor)
            old=set(w.u.agents)
            influenced=bool(born.intersection(pair))
            try:rw=w.rewrite(pair)
            except RuntimeError as exc:
                if 'capacity' in str(exc):break
                raise
            after=token(w.u,anchor)
            born.difference_update(old-set(w.u.agents))
            if influenced:born.update(set(w.u.agents)-old)
            if after!=before:
                records.append({'rule':rw['rule'],'before':before,'after':after,'derived':influenced})
    return {'events':records,'signature':[[e['before'],e['after']] for e in records],
            'derived_events':sum(e['derived'] for e in records),
            'anchor_survives':anchor[0] in w.u.agents,
            'direct_receiver_contact':direct_contact,
            'state':w.state()}


def port_round(state,*,anchor=OUTPUT,live_input='gamma'):
    responses={'gamma':pulse_port(state,'gamma',anchor=anchor),
               'delta':pulse_port(state,'delta',anchor=anchor),
               'no_material':pulse_port(state,'gamma',anchor=anchor,supply=False),
               'no_contact':pulse_port(state,'gamma',anchor=anchor,contact=False)}
    a=responses['gamma'];b=responses['delta']
    signal=bool(a['derived_events'] and b['derived_events'] and a['events'] and b['events']
                and a['signature']!=b['signature']
                and all(r['signature']!=responses[k]['signature'] for r in (a,b) for k in ('no_material','no_contact'))
                and all(r['anchor_survives'] and not r['direct_receiver_contact'] for r in (a,b)))
    return {'causal_port_signal':signal,
            'responses':{k:{key:v[key] for key in ('signature','derived_events','anchor_survives','direct_receiver_contact')}
                         for k,v in responses.items()},
            'state':responses[live_input]['state']}


def port_trial(damage,seed, *,rounds=4):
    w=BridgeWorld.setup(seed_141(),damage,seed)
    state=w.state();rows=[]
    for i in range(rounds):
        result=port_round(state,live_input=('gamma','delta','gamma','delta')[i])
        rows.append({'round':i+1,'qualified':result['causal_port_signal'],
                     'responses':result['responses'],'live_final_hash':digest(result['state'])})
        state=result['state']
    good=[r['qualified'] for r in rows]
    return {'damage':damage,'seed':seed,'passes':good,
            'two_consecutive':any(all(good[i:i+2]) for i in range(len(good)-1)),
            'three_consecutive':any(all(good[i:i+3]) for i in range(len(good)-2)),
            'rows':rows,'final_hash':digest(state)}


def port_screen(start=0,seeds=64, damages=(1,3,4,5)):
    rows=[port_trial(d,s) for d in damages for s in range(start,start+seeds)]
    return {'params':{'start':start,'seeds':seeds,'damages':list(damages),'rounds':4},
            'counts':{'trials':len(rows),
                      'any_round':sum(any(r['passes']) for r in rows),
                      'two_consecutive':sum(r['two_consecutive'] for r in rows),
                      'three_consecutive':sum(r['three_consecutive'] for r in rows)},
            'witnesses':[{'damage':r['damage'],'seed':r['seed'],'passes':r['passes']}
                         for r in rows if any(r['passes'])],
            'rows':rows}


def verify_report(path):
    old=json.loads(Path(path).read_text());p=old['params']
    fresh=port_screen(p['start'],p['seeds'],p['damages'])
    if fresh!=old:raise AssertionError('G016 port report differs')
    return {'verified':True,'counts':fresh['counts']}


def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['relay','screen','verify'])
    p.add_argument('--start',type=int,default=0);p.add_argument('--seeds',type=int,default=64)
    p.add_argument('--output',default='g016_port_screen.json');args=p.parse_args()
    if args.command=='relay':print(canonical(relay_experiment()))
    elif args.command=='screen':
        report=port_screen(args.start,args.seeds)
        Path(args.output).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
        print('PORT SCREEN',canonical(report['counts']))
    else:print('VERIFIED',canonical(verify_report(args.output)))

if __name__=='__main__':main()

# These functions are separate from CLI handling so experimental validation can
# relabel existing nodes without silently changing the physical world.
def relay_label_checks(count=64):
    """Relabel all original graph nodes, preserving source/output ports.

    The relay's native chain has exactly one active pair at each step, so the
    interface result should be independent of numeric ID scheduling.
    """
    import random
    baseline={s:relay_run(s) for s in SYMBOLS}
    failed=[]
    for k in range(count):
        ids=list(range(1,6));newids=ids[:]
        random.Random(k).shuffle(newids)
        mapping=dict(zip(ids,newids))
        for symbol in SYMBOLS:
            old=relay_base(4)
            u=Universe(capacity=old.capacity,fuel=old.fuel,next_id=6)
            u.agents={mapping[n]:s for n,s in old.agents.items()}
            for a,b in old.wires.items():
                if a<b:u.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
            n=u.new_agent(symbol);u.connect((mapping[1],0),(n,0))
            native=0
            while u.active_pairs():
                assert len(u.active_pairs())==1
                u.step();native+=1
            result=token(u,(mapping[5],1))
            if native!=baseline[symbol]['native_steps'] or result!=baseline[symbol]['receiver_token']:
                failed.append({'seed':k,'symbol':symbol})
    return {'tested':count*len(SYMBOLS),'passed':count*len(SYMBOLS)-len(failed),'failures':failed}


def port_label_checks(damage,seed,count=32):
    """Relabel all nodes/physical contact marks and transported receiver port."""
    from genesis_bridge import OUTPUT
    baseline=port_trial(damage,seed)
    start=BridgeWorld.setup(seed_141(),damage,seed)
    failed=[]
    for k in range(count):
        w,mapping=start.relabel(k)
        anchor=(mapping[OUTPUT[0]],OUTPUT[1]);state=w.state()
        for i in range(4):
            r=port_round(state,anchor=anchor,live_input=('gamma','delta','gamma','delta')[i])
            baseline_row=baseline['rows'][i]
            if (r['causal_port_signal']!=baseline_row['qualified'] or
                    r['responses']!=baseline_row['responses']):
                failed.append(k);break
            state=r['state']
    return {'tested':count,'passed':count-len(failed),'failed_seeds':failed}
