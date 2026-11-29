"""G-021: constructive finite annihilation cascades, with unmodified Genesis laws.

Modes:
  native: one initially active same-symbol pair triggers a sequence of N native
          same-symbol annihilations; *one activation*, NOT N input messages.
  contact: a quiescent prebuilt ladder receives N externally selected, sequential
           principal-principal contact edges; native rewrites provide readout.
           These are NOT isolated gamma/delta/epsilon input-agent messages.

All receiver observations use a fixed node's native auxiliary-1 port token.
This is designed mathematical circuitry, not emergent autonomous behavior.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, ARITY, digest
from g016_port import token
from g019_invariants import port_class


def make_ladder(stages: int = 7, mode: str = 'native', first_symbol: str = 'gamma'):
    """Return (world, receiver, stage principal pairs, terminal).

    The crossed gamma annihilation and parallel delta annihilation are wired
    differently. The transfer arm joins receiver to the next stage auxiliary;
    in native mode the other arm joins the next stage's two principal ports,
    enabling exactly one active pair at a time. In contact mode those principal
    ports are *free* until deliberately joined from outside.
    """
    if stages < 1:
        raise ValueError('stages must be positive')
    if mode not in ('native', 'contact'):
        raise ValueError('mode must be native or contact')
    if first_symbol not in ('gamma', 'delta'):
        raise ValueError('first_symbol must be gamma or delta')
    w = Universe(capacity=max(256, 2 * stages + 16), fuel=max(256, stages + 16))
    receiver = w.new_agent('delta')
    symbols = [first_symbol if k % 2 == 0 else ('delta' if first_symbol == 'gamma' else 'gamma')
               for k in range(stages)]
    pairs = [(w.new_agent(sym), w.new_agent(sym)) for sym in symbols]
    terminal_symbol = 'delta' if symbols[-1] == 'gamma' else 'gamma'
    terminal = w.new_agent(terminal_symbol)
    w.connect((receiver, 1), (pairs[0][0], 1))
    for index, (a, b) in enumerate(pairs):
        same_gamma = w.agents[a] == 'gamma'
        transfer = 2 if same_gamma else 1
        gate = 1 if same_gamma else 2
        following = (pairs[index + 1][0], 1) if index < stages - 1 else (terminal, 1)
        w.connect((b, transfer), following)
        if mode == 'native' and index < stages - 1:
            c, d = pairs[index + 1]
            w.connect((a, 2), (c, 0))
            w.connect((b, gate), (d, 0))
    if mode == 'native':
        w.connect((pairs[0][0], 0), (pairs[0][1], 0))
    w.validate()
    return w, receiver, pairs, terminal


def relabel_ladder(world, receiver, pairs, terminal, seed):
    """Rename agents without changing topology or port labels; roles follow names."""
    rng = random.Random(seed)
    old = sorted(world.agents)
    new = old[:]
    rng.shuffle(new)
    rename = dict(zip(old, new))
    fresh = Universe(capacity=world.capacity, fuel=world.fuel,
                     next_id=world.next_id, tick=world.tick)
    fresh.agents = {rename[n]: sym for n, sym in world.agents.items()}
    for a, b in world.wires.items():
        if a < b:
            fresh.connect((rename[a[0]], a[1]), (rename[b[0]], b[1]))
    fresh.validate()
    return fresh, rename[receiver], [(rename[a], rename[b]) for a, b in pairs], rename[terminal]


def run_ladder(stages=7, mode='native', first_symbol='gamma', relabel_seed=None,
               scheduler='min', scheduler_seed=42, with_history=False,
               stop_after=None):
    if scheduler not in ('min', 'max', 'random'):
        raise ValueError('bad scheduler')
    w, receiver, pairs, terminal = make_ladder(stages, mode, first_symbol)
    if relabel_seed is not None:
        w, receiver, pairs, terminal = relabel_ladder(w, receiver, pairs, terminal, relabel_seed)
    initial_state = w.state()
    rng = random.Random(scheduler_seed)
    history = []
    records = []
    previous_event_hash = digest({'g021': 'genesis-initial', 'state_hash': digest(initial_state)})

    def record_event(kind, payload):
        nonlocal previous_event_hash
        row = {'type': kind, **payload, 'state_hash': digest(w.state()), 'previous_event_hash': previous_event_hash}
        row['event_hash'] = digest({'previous_event_hash': previous_event_hash,
                                    'payload': {k: v for k, v in row.items() if k not in ('previous_event_hash', 'event_hash')}})
        previous_event_hash = row['event_hash']
        if with_history:
            history.append(row)

    original_token = token(w, (receiver, 1))
    initial_active = len(w.active_pairs())
    for stage, (a, b) in enumerate(pairs[:stop_after], 1):
        before = token(w, (receiver, 1))
        before_class = port_class(w, receiver, 1)
        if mode == 'contact':
            assert not w.active_pairs(), 'Contact mode must quiesce between external gates'
            w.connect((a, 0), (b, 0))
            assert token(w, (receiver, 1)) == before, 'external contact itself changed the observer'
            record_event('external_contact', {'stage': stage, 'pair': [a, b]})
        active = w.active_pairs()
        assert len(active) == 1 and set(active[0]) == {a, b}, (stage, active, a, b)
        chosen = active[0] if scheduler == 'min' else active[-1] if scheduler == 'max' else rng.choice(active)
        rule = w.rewrite(*chosen)
        record_event('native_rewrite', {'stage': stage, 'pair': list(chosen), 'rule': rule})
        after = token(w, (receiver, 1))
        after_class = port_class(w, receiver, 1)
        assert rule in ('gamma-gamma', 'delta-delta')
        assert after != before
        assert after_class == before_class == 'mutable_auxiliary'
        assert receiver in w.agents
        records.append({'stage': stage, 'rule': rule, 'before': before, 'after': after,
                        'before_class': before_class, 'after_class': after_class,
                        'receiver_survives': True, 'remaining_agents': len(w.agents),
                        'state_hash': digest(w.state())})
    if stop_after is None or stop_after == stages:
        assert not w.active_pairs(), w.active_pairs()
        assert len(w.agents) == 2
    out = {'stages': stages, 'mode': mode, 'first_symbol': first_symbol,
           'scheduler': scheduler, 'receiver_survives': receiver in w.agents,
           'initial_active_pairs': initial_active, 'external_contacts': len(records) if mode == 'contact' else 0,
           'native_rewrites': len(records), 'observable_changes': len(records),
           'remaining_mutable': port_class(w, receiver, 1) == 'mutable_auxiliary',
           'initial_token': original_token, 'final_token': token(w, (receiver, 1)),
           'final_agents': len(w.agents), 'initial_hash': digest(initial_state),
           'final_hash': digest(w.state()), 'records': records,
           'terminal': terminal, 'receiver': receiver}
    if with_history:
        out.update({'initial_state': initial_state, 'final_state': w.state(),
                    'events': history, 'last_event_hash': previous_event_hash,
                    'pairs': [list(p) for p in pairs]})
    return out


def replay(result):
    w = Universe.from_state(result['initial_state'])
    previous = digest({'g021': 'genesis-initial', 'state_hash': digest(w.state())})
    native = contacts = 0
    for row in result['events']:
        assert row['previous_event_hash'] == previous
        expected = digest({'previous_event_hash': previous,
                           'payload': {k: v for k, v in row.items() if k not in ('previous_event_hash', 'event_hash')}})
        assert expected == row['event_hash']
        if row['type'] == 'external_contact':
            assert not w.active_pairs()
            a, b = row['pair']
            w.connect((a, 0), (b, 0))
            contacts += 1
        elif row['type'] == 'native_rewrite':
            a, b = row['pair']
            assert w.wires.get((a, 0)) == (b, 0)
            assert w.rewrite(a, b) == row['rule']
            native += 1
        else:
            raise AssertionError('Unknown history event')
        assert digest(w.state()) == row['state_hash']
        previous = row['event_hash']
    assert digest(w.state()) == result['final_hash']
    assert w.state() == result['final_state']
    assert previous == result['last_event_hash']
    return {'verified': True, 'native_rewrites': native, 'external_contacts': contacts,
            'events': len(result['events']), 'final_hash': digest(w.state())}


def wire_cut_control(stages=7, gate_after=2):
    """Cut one prebuilt gate. This prevents later annihilations without adding laws."""
    if not 1 <= gate_after < stages:
        raise ValueError('gate_after must be within 1..stages-1')
    w, receiver, pairs, _ = make_ladder(stages, 'native')
    a = pairs[gate_after - 1][0]
    c = pairs[gate_after][0]
    x, y = (a, 2), (c, 0)
    assert w.wires[x] == y
    del w.wires[x]
    del w.wires[y]
    start = token(w, (receiver, 1))
    changes = 0
    while w.active_pairs():
        before = token(w, (receiver, 1))
        w.step()
        changes += token(w, (receiver, 1)) != before
    return {'stages': stages, 'cut_after': gate_after, 'native_rewrites': w.tick,
            'observable_changes': changes, 'initial': start,
            'final': token(w, (receiver, 1)), 'remaining_agents': len(w.agents)}


def isolated_input_control(stages=7, symbol='delta'):
    """Apply the original isolated-input-agent protocol to dormant contact ladder.

    A single agent is attached to stage one's free principal, rather than
    externally connecting the two preexisting matching principals. Tests whether
    'contact-triggered changes' can be counted as traditional isolated messages.
    """
    if symbol not in ARITY: raise ValueError('bad symbol')
    w, receiver, pairs, _ = make_ladder(stages, 'contact')
    before = token(w, (receiver, 1))
    inp = w.new_agent(symbol)
    w.connect((pairs[0][0], 0), (inp, 0))
    rules = []
    while w.active_pairs() and len(rules) < 100:
        rules.append(w.step()['rule'])
    return {'input': symbol, 'before': before, 'after': token(w, (receiver, 1)),
            'receiver_survives': receiver in w.agents,
            'port_class': port_class(w, receiver, 1),
            'native_rewrites': len(rules), 'rules': rules,
            'remaining_active': len(w.active_pairs())}


def terminal_input_control(stages=7, symbol='delta'):
    """Attempt to extend completed native cascade with isolated gamma/delta/epsilon."""
    w, receiver, pairs, terminal = make_ladder(stages, 'native')
    while w.active_pairs(): w.step()
    before = token(w, (receiver, 1))
    inp = w.new_agent(symbol)
    w.connect((terminal, 0), (inp, 0))
    rules=[]
    while w.active_pairs() and len(rules)<100:
        rules.append(w.step()['rule'])
    return {'input': symbol, 'before': before, 'after': token(w, (receiver, 1)),
            'port_class': port_class(w, receiver, 1), 'receiver_survives': receiver in w.agents,
            'rules': rules, 'native_rewrites': len(rules)}


def experiment():
    lengths=[1,2,7,12,32,64,96]
    constructed=[]
    for n in lengths:
        for mode in ('native','contact'):
            for first in ('gamma','delta'):
                r=run_ladder(n,mode,first)
                constructed.append({'length': n, 'mode': mode, 'first': first,
                                    'rewrites':r['native_rewrites'],'contacts':r['external_contacts'],
                                    'changes':r['observable_changes'], 'receiver_survives':r['receiver_survives'],
                                    'mutable_after':r['remaining_mutable'],'final_agents':r['final_agents']})
    relabels=[]
    for mode in ('native','contact'):
        for first in ('gamma','delta'):
            baseline=run_ladder(7,mode,first)
            expected=[(x['rule'],x['before'],x['after'],x['after_class']) for x in baseline['records']]
            passed=0
            for seed in range(64):
                candidate=run_ladder(7,mode,first,relabel_seed=90000+seed)
                got=[(x['rule'],x['before'],x['after'],x['after_class']) for x in candidate['records']]
                passed+=got==expected
            relabels.append({'mode':mode, 'first':first,'tested':64,'passed':passed})
    schedulers=[]
    for mode in ('native','contact'):
        original=run_ladder(12,mode)
        expected=[(x['rule'],x['after']) for x in original['records']]
        for scheduler in ('min','max','random'):
            for seed in range(8):
                r=run_ladder(12,mode,scheduler=scheduler,scheduler_seed=seed)
                schedulers.append({'mode':mode,'scheduler':scheduler,'seed':seed,
                                   'matched':[(x['rule'],x['after']) for x in r['records']]==expected})
    return {'objective':'G-021 constructive same-symbol annihilation cascade',
            'semantics':{'native':'one initially active pair triggers all rewrites; NOT independent messages',
                         'contact':'external contact edge per round; NOT isolated agent input or autonomous contact'},
            'constructed':constructed,'relabels':relabels,
            'scheduler_trials':{'total':len(schedulers),'passed':sum(x['matched'] for x in schedulers)},
            'wire_cut_control':wire_cut_control(),
            'dormant_no_contact':{'active_pairs':len(make_ladder(7,'contact')[0].active_pairs())},
            'isolated_input_controls':[isolated_input_control(7,s) for s in ('gamma','delta','epsilon')],
            'terminal_input_controls':[terminal_input_control(7,s) for s in ('gamma','delta','epsilon')]}


def make_archive():
    histories = [run_ladder(7,'native',with_history=True),
                 run_ladder(12,'native',first_symbol='delta',with_history=True),
                 run_ladder(7,'contact',with_history=True),
                 run_ladder(12,'contact',first_symbol='delta',with_history=True)]
    checks=[replay(result) for result in histories]
    return {'purpose':'native-only vs externally gated constructed cascades',
            'histories':histories,'self_checks':checks}


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=('experiment','archive','verify'))
    parser.add_argument('--out',default=None)
    args=parser.parse_args()
    if args.command=='verify':
        source=json.loads(Path(args.out or 'g021_archive.json').read_text())
        out=[replay(w) for w in source['histories']]
        print(json.dumps(out,indent=2,sort_keys=True))
    else:
        result=experiment() if args.command=='experiment' else make_archive()
        dest=Path(args.out or ('g021_report.json' if args.command=='experiment' else 'g021_archive.json'))
        dest.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(str(dest), 'entries',len(result['constructed'] if args.command=='experiment' else result['histories']))
