"""G-027 controls for the unmet two-message objective.

The second-stage tests deliberately allow an easier-than-required receiver-
relative destination selection. They DO NOT establish a fixed spatial dock or
native input renewal. Failure in these bounded families is not an impossibility
proof for arbitrary Genesis circuits.
"""
from __future__ import annotations
import argparse, collections, itertools, json
from pathlib import Path
from genesis_kernel import Universe, ARITY
from g016_port import token
from g019_invariants import port_class
from g025_codec import pairings
from g027_decoder import arm
from g024_renewal import run as run_preencoded

ROOT=Path(__file__).resolve().parent
SYMBOLS=('gamma','delta')


def second_packet(state,receiver,symbol,*,helper='gamma',neutral='gamma',shape=()):
    w=Universe.from_state(state)
    old=token(w,(receiver,1))
    peer=w.wires.get((receiver,1))
    if peer is None or peer[1]==0 or (peer[0],0) in w.wires:return None
    gate=peer[0]
    packet=w.new_agent(symbol)
    h=w.new_agent(helper)
    n=w.new_agent(neutral)
    ports=((packet,1),(packet,2),(h,0),(h,1),(h,2),(n,0),(n,1),(n,2))
    try:
        for a,b in shape:
            if not w._valid_port(ports[a]) or not w._valid_port(ports[b]):return None
            w.connect(ports[a],ports[b])
        if w.active_pairs():return None
        w.connect((packet,0),(gate,0))
    except (ValueError,AssertionError):return None
    assert token(w,(receiver,1))==old
    rules=[]
    try:
        for _ in range(64):
            pair=w.active_pairs()
            if not pair:break
            rules.append(w.rewrite(*pair[0]))
        else:return None
    except (RuntimeError,AssertionError):return None
    t=token(w,(receiver,1))
    return {'changed':t!=old,'after':t,'receiver_mutable':
            receiver in w.agents and port_class(w,receiver,1)=='mutable_auxiliary',
            'rules':rules}


def second_shape_search(candidate):
    r=candidate['roles']['receiver']
    first={s:arm(candidate,s,history=True)['final_state'] for s in SYMBOLS}
    shapes=pairings(8)
    counts=collections.Counter()
    for helper,neutral in itertools.product(('gamma','delta','epsilon'),repeat=2):
        for shape in shapes:
            counts['packet_designs']+=1
            outcomes={a+b:second_packet(first[a],r,b,helper=helper,neutral=neutral,shape=shape)
                      for a,b in itertools.product(SYMBOLS,repeat=2)}
            if any(v is None for v in outcomes.values()):continue
            counts['all_four_valid']+=1
            if all(v['changed'] for v in outcomes.values()):counts['all_four_changed']+=1
            if all(v['receiver_mutable'] for v in outcomes.values()):counts['all_four_mutable']+=1
            if all(v['changed'] and v['receiver_mutable'] for v in outcomes.values()):
                counts['all_four_changed_mutable']+=1
                if all(outcomes[a+'gamma']['after']!=outcomes[a+'delta']['after'] for a in SYMBOLS):
                    counts['all_four_decoded_and_mutable']+=1
    return dict(counts)


def basic_second_control(candidate):
    r=candidate['roles']['receiver']
    rows={}
    for a,b in itertools.product(SYMBOLS,repeat=2):
        first=arm(candidate,a,history=True)
        outputs={}
        for mode in ('loop','helper'):
            u=Universe.from_state(first['final_state'])
            old=token(u,(r,1))
            peer=u.wires.get((r,1))
            if peer is None or peer[1]==0 or (peer[0],0) in u.wires:
                outputs[mode]={'eligible':False}
                continue
            gate=peer[0];p=u.new_agent(b)
            if mode=='loop':u.connect((p,1),(p,2))
            else:
                h=u.new_agent('delta');u.connect((p,1),(h,0))
            u.connect((p,0),(gate,0))
            assert token(u,(r,1))==old
            rules=[]
            for _ in range(64):
                prs=u.active_pairs()
                if not prs:break
                rules.append(u.rewrite(*prs[0]))
            else:raise AssertionError('Second packet did not quiesce')
            new=token(u,(r,1))
            outputs[mode]={'eligible':True,'changed':old!=new,
                           'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary',
                           'after':new,'rules':rules}
        rows[a[0]+b[0]]=outputs
    return rows


def preencoded_baseline():
    patterns=[]
    for pattern,first in itertools.product(('uniform','alternating'),SYMBOLS):
        expected=[first if pattern=='uniform' or i%2==0 else ('delta' if first=='gamma' else 'gamma') for i in range(2)]
        outcomes={}
        for word in itertools.product(SYMBOLS,repeat=2):
            r=run_preencoded(word,stages=3,pattern=pattern,first_symbol=first)
            outcomes[''.join(s[0] for s in word)]={'complete':r['all_processed'],
                'receiver_mutable':r['receiver_mutable'],'changed':r['changed_rounds'],
                'dock_count':r['future_contact_slots']}
        patterns.append({'program':pattern+'/'+first,'expected':''.join(s[0] for s in expected),
                         'words':outcomes,'success_count':sum(v['complete'] and v['changed']==2 and v['receiver_mutable'] for v in outcomes.values())})
    return patterns


def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('run','verify'))
    args=ap.parse_args()
    data=json.loads((ROOT/'g027_results.json').read_text())
    path=ROOT/'g027_sequence_results.json'
    if args.command=='run':
        primary=data['cohorts'][0]['witnesses']
        out={'G024_two_message_baseline':preencoded_baseline(),
             'receiver_relative_second_packet':{str(i):basic_second_control(w) for i,w in enumerate(primary)},
             'three_agent_packet_shape_screen':{str(i):second_shape_search(primary[i]) for i in (0,1)},
             'conclusion':'No all-four-word reusable decoder in tested families. No fixed spatial interface was achieved.'}
        path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'baseline_programs':len(out['G024_two_message_baseline']),
              'baseline_successful_words':sum(x['success_count'] for x in out['G024_two_message_baseline']),
              'three_agent_shape_screens':out['three_agent_packet_shape_screen']},sort_keys=True))
    else:
        existing=json.loads(path.read_text())
        assert existing['G024_two_message_baseline']==preencoded_baseline()
        primary=data['cohorts'][0]['witnesses']
        assert existing['receiver_relative_second_packet']=={str(i):basic_second_control(w) for i,w in enumerate(primary)}
        assert existing['three_agent_packet_shape_screen']=={str(i):second_shape_search(primary[i]) for i in (0,1)}
        print(json.dumps({'verified':True,'packet_designs':sum(
            x['packet_designs'] for x in existing['three_agent_packet_shape_screen'].values())}))
if __name__=='__main__':main()
