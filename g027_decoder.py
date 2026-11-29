"""G-027 native-law decoder with a mutable receiver port.

This intentionally does NOT claim a two-message universal channel.
Prepared packets are connected externally at one predefined gate principal;
the same graph (other than the input symbol) is used in both runs.
All graph rewrites use the unchanged genesis_kernel.Universe.rewrite method.
"""
from __future__ import annotations
import argparse, collections, itertools, json, random
from pathlib import Path
from genesis_kernel import ARITY, Universe, digest
from g016_port import token
from g019_invariants import port_class

ROOT = Path(__file__).resolve().parent
SYMBOLS=('gamma','delta')


def random_candidate(rng:random.Random):
    """Deterministic bounded graph sampler, no preprogrammed success shapes."""
    u=Universe(capacity=150,fuel=100)
    r=u.new_agent('delta')
    g=u.new_agent(rng.choice(SYMBOLS))
    nbase=rng.randrange(1,8)
    base=[u.new_agent(rng.choice(('gamma','delta','epsilon'))) for _ in range(nbase)]
    p=u.new_agent('gamma')  # symbol is externally prepared per input arm
    h=u.new_agent(rng.choice(('gamma','delta','epsilon')))
    npack=rng.randrange(0,5)
    package=[u.new_agent(rng.choice(('gamma','delta','epsilon'))) for _ in range(npack)]
    packet_nodes=[p,h]+package
    for group in ([r,g]+base,packet_nodes):
        ports=[(n,x) for n in group for x in range(ARITY[u.agents[n]]+1)
               if not(n==g and x==0) and not(n==p and x==0)]
        rng.shuffle(ports)
        while len(ports)>1 and rng.random()<rng.uniform(.65,.95):
            x=ports.pop()
            available=[i for i,y in enumerate(ports) if x!=y and not(x[1]==0 and y[1]==0)]
            if not available:continue
            y=ports.pop(rng.choice(available))
            u.connect(x,y)
    if not u.wires.get((r,1)) or u.active_pairs():return None
    if not any(a[0] in packet_nodes and b[0] in packet_nodes for a,b in u.wires.items()):return None
    # Require a path from monitored receiver to the gate before input.
    reached={r}
    for _ in range(10):
        reached.update(b[0] for a,b in u.wires.items() if a[0] in reached)
    if g not in reached:return None
    return {'initial_state':u.state(),'roles':{'receiver':r,'gate':g,'packet':p}}


def arm(candidate, symbol, *,contact=True,cut=False,scheduler='min',schedule_seed=0,
        relabel_seed=None, history=False):
    if symbol not in SYMBOLS:raise ValueError('Binary symbol required')
    if scheduler not in ('min','max','random'):raise ValueError('Bad scheduler')
    u=Universe.from_state(candidate['initial_state'])
    r,g,p=[candidate['roles'][k] for k in ('receiver','gate','packet')]
    if cut:
        other=u.wires.pop((r,1))
        assert u.wires.pop(other)==(r,1)
    if relabel_seed is not None:
        ids=sorted(u.agents);shuffled=ids[:];random.Random(relabel_seed).shuffle(shuffled)
        mapping=dict(zip(ids,shuffled))
        v=Universe(capacity=u.capacity,fuel=u.fuel,next_id=u.next_id,tick=u.tick)
        v.agents={mapping[n]:s for n,s in u.agents.items()}
        for a,b in u.wires.items():
            if a<b:v.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
        u=v;r,g,p=mapping[r],mapping[g],mapping[p]
    initial=u.state()
    before=token(u,(r,1))
    # This is packet preparation, not a native rewrite.
    u.agents[p]=symbol
    prepared=u.state()
    if contact:u.connect((p,0),(g,0))
    attached=u.state()
    assert token(u,(r,1))==before,'Experimental host touched output directly'
    rng=random.Random(schedule_seed);rules=[];events=[]
    for index in range(60):
        pairs=u.active_pairs()
        if not pairs:break
        pair=(pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max'
              else rng.choice(pairs))
        rule=u.rewrite(*pair);rules.append(rule)
        if history:
            events.append({'pair':list(pair),'rule':rule,'state_hash':digest(u.state()),
                           'receiver_token':token(u,(r,1))})
    else:raise RuntimeError('Rewrite horizon exhausted')
    output=token(u,(r,1))
    result={'input':symbol,'contact':contact,'cut':cut,'before':before,'after':output,
            'changed':before!=output,'receiver_survives':r in u.agents,
            'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary',
            'quiescent':not u.active_pairs(),'rules':rules,'native_rewrites':len(rules),
            'initial_hash':digest(initial),'prepared_hash':digest(prepared),
            'attached_hash':digest(attached),'final_hash':digest(u.state()),
            'receiver_id':r,'gate_id':g,'packet_id':p}
    if history:
        result.update({'initial_state':initial,'prepared_state':prepared,
                       'attached_state':attached,'final_state':u.state(),'events':events})
    return result


def qualifying(a,b):
    return (all(x['changed'] and x['receiver_survives'] and x['receiver_mutable'] and
                x['quiescent'] for x in (a,b)) and a['after']!=b['after'])



def quick_arm(candidate, symbol):
    """Screen-only evaluator: avoid expensive state hashing on failures.

    The positive witnesses are separately reexecuted by arm() with hash-linked
    native-event traces, so this fast pass does not replace replay evidence.
    """
    u=Universe.from_state(candidate['initial_state'])
    r,g,p=[candidate['roles'][k] for k in ('receiver','gate','packet')]
    u.agents[p]=symbol
    before=token(u,(r,1))
    u.connect((p,0),(g,0))
    for _ in range(35):
        pairs=u.active_pairs()
        if not pairs:break
        u.rewrite(*pairs[0])
    else:raise RuntimeError('Search horizon exhausted')
    output=token(u,(r,1))
    return {'after':output,'changed':output!=before,'receiver_survives':r in u.agents,
            'receiver_mutable':r in u.agents and port_class(u,r,1)=='mutable_auxiliary'}


def screen(seed, attempts, retain=3):
    rng=random.Random(seed)
    counts=collections.Counter();examples=[]
    for i in range(attempts):
        c=random_candidate(rng)
        if c is None:continue
        counts['eligible']+=1
        try:
            a=quick_arm(c,'gamma');b=quick_arm(c,'delta')
        except (ValueError,RuntimeError,AssertionError):continue
        counts['valid']+=1
        if a['changed'] and b['changed'] and a['receiver_survives'] and b['receiver_survives']:
            counts['both_changed']+=1
            if a['after']!=b['after']:
                counts['distinct']+=1
                if a['receiver_mutable'] and b['receiver_mutable']:
                    counts['distinct_mutable']+=1
                    if len(examples)<retain:
                        c.update({'attempt_index':i,'cohort_seed':seed})
                        examples.append(c)
    return {'seed':seed,'attempts':attempts,'counts':dict(counts),'witnesses':examples}


def verify_history(result):
    u=Universe.from_state(result['initial_state'])
    assert digest(u.state())==result['initial_hash']
    u.agents[result['packet_id']]=result['input']
    assert digest(u.state())==result['prepared_hash']
    if result['contact']:u.connect((result['packet_id'],0),(result['gate_id'],0))
    assert digest(u.state())==result['attached_hash']
    for event in result['events']:
        assert u.rewrite(*event['pair'])==event['rule']
        assert digest(u.state())==event['state_hash']
        assert token(u,(result['receiver_id'],1))==event['receiver_token']
    assert digest(u.state())==result['final_hash']
    assert u.state()==result['final_state']
    return len(result['events'])


def selected_results(candidate):
    arms={sym:arm(candidate,sym,history=True) for sym in SYMBOLS}
    arms.update({f'no_contact_{sym}':arm(candidate,sym,contact=False,history=True) for sym in SYMBOLS})
    arms.update({f'cut_{sym}':arm(candidate,sym,cut=True,history=True) for sym in SYMBOLS})
    assert qualifying(arms['gamma'],arms['delta'])
    assert all(arms[f'no_contact_{s}']['native_rewrites']==0 for s in SYMBOLS)
    assert all(arms[f'cut_{s}']['after']['status']=='free' for s in SYMBOLS)
    for result in arms.values():verify_history(result)
    return arms


def robustness(candidate,count=64):
    standard={s:arm(candidate,s)['after'] for s in SYMBOLS}
    rows=[]
    for scheduler in ('min','max','random'):
        passed=0
        for seed in range(count):
            responses={s:arm(candidate,s,scheduler=scheduler,schedule_seed=seed,
                            relabel_seed=seed)['after'] for s in SYMBOLS}
            passed+=responses==standard
        rows.append({'scheduler':scheduler,'passed':passed,'total':count})
    return rows


def main():
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=('run','verify'))
    parser.add_argument('--full',action='store_true',help='Rerun all three full search cohorts')
    a=parser.parse_args();path=ROOT/'g027_results.json'
    if a.command=='run':
        cohorts=[screen(270027,160000),screen(270028,100000),screen(270029,100000)]
        selected=cohorts[0]['witnesses'][-1] # native-symbol gamma vs delta witness
        arms=selected_results(selected)
        data={'experiment':'G-027','goal':'Two-message binary decoding at fixed spatial inlet',
              'primary_goal_met':False,'one_use_mutable_decoder_found':True,
              'cohorts':cohorts,'selected':selected,'selected_arms':arms,
              'selected_robustness':robustness(selected),
              'limitations':'First input only; no unique second native gate exposure; no four-word two-message channel'}
        path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
        print(json.dumps({'attempts':sum(c['attempts'] for c in cohorts),
             'eligible':sum(c['counts'].get('eligible',0) for c in cohorts),
             'mutable_decoders':sum(c['counts'].get('distinct_mutable',0) for c in cohorts),
             'selected_gamma':arms['gamma']['after'],'selected_delta':arms['delta']['after'],
             'robustness':data['selected_robustness']},sort_keys=True))
    else:
        data=json.loads(path.read_text())
        assert data['primary_goal_met'] is False
        selected=data['selected'];expect=data['selected_arms']
        actual=selected_results(selected)
        assert actual==expect
        assert robustness(selected)==data['selected_robustness']
        assert all(x['passed']==x['total'] for x in data['selected_robustness'])
        if a.full:
            for item in data['cohorts']:
                assert screen(item['seed'],item['attempts'])==item
        print(json.dumps({'verified':True,'full_search':a.full,
                          'histories':len(expect),'native_rewrites_replayed':sum(len(x['events']) for x in expect.values()),
                          'cohorts':len(data['cohorts'])},sort_keys=True))

if __name__=='__main__':main()
