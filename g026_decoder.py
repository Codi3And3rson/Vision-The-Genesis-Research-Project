"""G-026: bounded, native-law one-use binary decoder.

Experiment laws are inherited from genesis_kernel.Universe without modification.
The fixed receiver watches only its auxiliary-1 port. The externally supplied
packet is a variable gamma/delta agent plus an identical helper; its principal
attaches to the same free port in either arm. No input-specific rewiring occurs.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from pathlib import Path
from genesis_kernel import Universe, ARITY, digest
from g016_port import token
from g019_invariants import port_class

ROOT=Path(__file__).resolve().parent
SYMBOLS=('gamma','delta')


def build(gate='delta',gate_aux=1):
    if gate not in SYMBOLS or gate_aux not in (1,2): raise ValueError('Invalid gate')
    u=Universe(capacity=256, fuel=128)
    receiver=u.new_agent('delta')
    g=u.new_agent(gate)
    u.connect((receiver,1),(g,gate_aux))
    u.validate()
    assert not u.active_pairs()
    return u,receiver,g


def attach(u,g,symbol,*,helper='delta',packet_aux=1,helper_port=0,contact=True):
    if symbol not in SYMBOLS:raise ValueError('Binary input only')
    if helper not in ARITY or not 0<=helper_port<=ARITY[helper]:raise ValueError('Invalid helper')
    if packet_aux not in (1,2):raise ValueError('Invalid packet auxiliary port')
    packet=u.new_agent(symbol)
    h=u.new_agent(helper)
    u.connect((packet,packet_aux),(h,helper_port))
    if contact:u.connect((packet,0),(g,0))
    u.validate()
    return packet,h


def relabel(u,receiver,g,*,seed):
    rng=random.Random(seed)
    old=sorted(u.agents); new=old[:];rng.shuffle(new)
    ids=dict(zip(old,new))
    v=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
    v.agents={ids[n]:sym for n,sym in u.agents.items()}
    for a,b in u.wires.items():
        if a<b:v.connect((ids[a[0]],a[1]),(ids[b[0]],b[1]))
    v.validate()
    return v,ids[receiver],ids[g]


def run(symbol,*,gate='delta',helper='delta',packet_aux=1,gate_aux=1,
        helper_port=0,contact=True,cut=False,relabel_seed=None,scheduler='min',
        schedule_seed=0,trace=False):
    if scheduler not in ('min','max','random'):raise ValueError('Invalid scheduler')
    u,r,g=build(gate,gate_aux)
    if cut:
        a,b=(r,1),(g,gate_aux)
        del u.wires[a];del u.wires[b]
    if relabel_seed is not None:u,r,g=relabel(u,r,g,seed=relabel_seed)
    base=u.state();before=token(u,(r,1))
    packet=None;h=None
    if symbol is not None:
        packet,h=attach(u,g,symbol,helper=helper,packet_aux=packet_aux,
                       helper_port=helper_port,contact=contact)
    attach_state=u.state()
    direct_impact=before!=token(u,(r,1))
    rng=random.Random(schedule_seed)
    rules=[]; events=[]; changed=False; earliest=None
    for idx in range(64):
        pairs=u.active_pairs()
        if not pairs:break
        pair=(pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max'
              else rng.choice(pairs))
        old_tok=token(u,(r,1))
        rule=u.rewrite(*pair)
        tok=token(u,(r,1))
        if tok!=old_tok:
            changed=True
            if earliest is None:earliest=idx+1
        event={'pair':list(pair),'rule':rule,'state_hash':digest(u.state()),
               'receiver_token':tok}
        events.append(event);rules.append(rule)
    else:
        raise AssertionError('Unfinished interaction within 64 rewrites')
    result={'symbol':symbol,'gate':gate,'helper':helper,'packet_aux':packet_aux,
            'gate_aux':gate_aux,'helper_port':helper_port,'contact':contact,'cut':cut,
            'before':before,'after':token(u,(r,1)),
            'receiver_survives':r in u.agents,'receiver_mutable':r in u.agents and
                     port_class(u,r,1)=='mutable_auxiliary',
            'receiver_id':r,'gate_id':g,'native_rewrites':len(rules),'rules':rules,
            'native_output_change':changed,'first_output_rewrite':earliest,
            'direct_attachment_impact':direct_impact,'initial_hash':digest(base),
            'attached_hash':digest(attach_state),'final_hash':digest(u.state()),
            'quiescent':not u.active_pairs()}
    if trace:result.update({'initial_state':base,'attached_state':attach_state,
                            'final_state':u.state(),'events':events,
                            'packet_id':packet,'helper_id':h})
    return result


def success(a,b,ctrl):
    """Predeclared minimal decoder: distinct linked symbols, no active sham."""
    return (a['receiver_survives'] and b['receiver_survives'] and
        a['native_output_change'] and b['native_output_change'] and
        a['native_rewrites']>0 and b['native_rewrites']>0 and
        not a['direct_attachment_impact'] and not b['direct_attachment_impact'] and
        a['after'].get('status')=='linked' and b['after'].get('status')=='linked' and
        a['after'].get('symbol')!=b['after'].get('symbol') and
        a['after']!=ctrl['after'] and b['after']!=ctrl['after'] and
        ctrl['native_rewrites']==0)


def survey():
    rows=[];good=[]
    for gate,helper,packet_aux,gate_aux in itertools.product(SYMBOLS, ARITY, (1,2),(1,2)):
        for helper_port in range(ARITY[helper]+1):
            props=dict(gate=gate,helper=helper,packet_aux=packet_aux,
                       gate_aux=gate_aux,helper_port=helper_port)
            try:
                a=run('gamma',**props);b=run('delta',**props);z=run(None,**props)
                accepted=success(a,b,z)
                record={'design':props,'gamma':a['after'],'delta':b['after'],
                        'gamma_rewrites':a['native_rewrites'],
                        'delta_rewrites':b['native_rewrites'],
                        'decoder':accepted,
                        'both_mutable':a['receiver_mutable'] and b['receiver_mutable']}
                if accepted:good.append(record)
                rows.append(record)
            except (RuntimeError,AssertionError,ValueError) as exc:
                rows.append({'design':props,'error':type(exc).__name__})
    return {'designs':len(rows),'binary_arms':len(rows)*2,
            'decoders':len(good),
            'both_mutable_decoders':sum(g['both_mutable'] for g in good),
            'examples':good[:12],'all_designs':rows}


def verify_witness(trial):
    """Independently replay native events beginning at the recorded PRE-input world."""
    u=Universe.from_state(trial['initial_state'])
    assert digest(u.state())==trial['initial_hash']
    if trial['symbol'] is not None:
        packet,helper=attach(u,trial['gate_id'],trial['symbol'],
           helper=trial['helper'],packet_aux=trial['packet_aux'],
           helper_port=trial['helper_port'],contact=trial['contact'])
        assert packet==trial['packet_id'] and helper==trial['helper_id']
    assert digest(u.state())==trial['attached_hash']
    for ev in trial['events']:
        assert u.rewrite(*ev['pair'])==ev['rule']
        assert digest(u.state())==ev['state_hash']
        assert token(u,(trial['receiver_id'],1))==ev['receiver_token']
    assert digest(u.state())==trial['final_hash']
    assert u.state()==trial['final_state']
    return {'verified':True,'steps':len(trial['events']),
            'initial_hash':trial['initial_hash'],'final_hash':trial['final_hash']}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('run','verify'))
    args=parser.parse_args()
    path=ROOT/'g026_results.json'
    if args.command=='run':
        params=dict(gate='delta',helper='delta',packet_aux=1,gate_aux=1,helper_port=0)
        arms={s:run(s,trace=True,**params) for s in ('gamma','delta')}
        arms['no_input']=run(None,trace=True,**params)
        arms['no_contact_gamma']=run('gamma',contact=False,trace=True,**params)
        arms['no_contact_delta']=run('delta',contact=False,trace=True,**params)
        arms['cut_gamma']=run('gamma',cut=True,trace=True,**params)
        arms['cut_delta']=run('delta',cut=True,trace=True,**params)
        s=survey()
        data={'experiment':'G-026','goal':'One-use two-symbol native output decoder',
              'params':params,'minimal_decoder_verified':success(arms['gamma'],arms['delta'],arms['no_input']),
              'survey':s,'arms':arms,'node_id_trials':64,'schedulers':['min','max','random'],
              'limitations':'One-use decoder; both output ports locked to principals; does not accept a second message'}
        path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'minimal_decoder_verified':data['minimal_decoder_verified'],
           'survey_designs':s['designs'],'survey_decoders':s['decoders'],
           'both_mutable_decoders':s['both_mutable_decoders'],
           'gamma':arms['gamma']['after'],'delta':arms['delta']['after']},sort_keys=True))
    else:
        data=json.loads(path.read_text());s=survey()
        assert s==data['survey']
        params=data['params']
        assert data['minimal_decoder_verified']
        for name,t in data['arms'].items():
            if name=='no_input': fresh=run(None,trace=True,**params)
            elif name.startswith('no_contact_'):fresh=run(name.rsplit('_',1)[-1],contact=False,trace=True,**params)
            elif name.startswith('cut_'):fresh=run(name.rsplit('_',1)[-1],cut=True,trace=True,**params)
            else:fresh=run(name,trace=True,**params)
            assert fresh==t,(name,'recomputation mismatch')
            verify_witness(t)
        for seed in range(64):
            a=run('gamma',relabel_seed=seed,**params)
            b=run('delta',relabel_seed=seed,**params)
            z=run(None,relabel_seed=seed,**params)
            assert success(a,b,z),('relabel',seed)
        for sched in ('min','max','random'):
            for seed in range(16):
                a=run('gamma',scheduler=sched,schedule_seed=seed,**params)
                b=run('delta',scheduler=sched,schedule_seed=seed,**params)
                z=run(None,scheduler=sched,schedule_seed=seed,**params)
                assert success(a,b,z),('scheduler',sched,seed)
        print(json.dumps({'verified':True,'replayed_worlds':len(data['arms']),
                          'relabelings':64,'scheduler_checks':48,
                          'survey_designs':s['designs'],'decoder_designs':s['decoders']}))

if __name__=='__main__':main()
