"""G-035: branch-dependent, rewrite-active gate carrier under unchanged Genesis rules.

All creation, input packet preparation/contact and counterfactual interventions
are host actions; ONLY Universe.rewrite is a native transformation.

Success distinguishes three progressively stronger claims:
  (1) branch-dependent *internal topology* that is active before gate release,
  (2) that topology is necessary for native release in each branch,
  (3) decoded *semantics* control release (NOT established by 1 + 2).
Numeric IDs of newly created agents do not identify the same physical agent
across independent input-branch histories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g019_invariants import port_class
from g030_coupling import sever
from g033_factoring import checkpoint
from g034_mediation import original_states, design

ROOT = Path(__file__).resolve().parent
SYMS = ('gamma', 'delta')
METHODS = ('one_output', 'two_output', 'three_output', 'two_local', 'one_local', 'one_latch')
KERNEL_SHA = '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'


def carrier_at_checkpoint(cp):
    """Find carrier *by present topology*, never by generated numeric node ID."""
    u = Universe.from_state(cp['state'])
    roles = cp['roles']
    gate = roles['next_gate']
    if gate not in u.agents or roles['receiver'] not in u.agents:
        return None
    link = u.wires.get((gate, 0))
    if not link or link[1] == 0:
        return None
    carrier, port = link
    partner_port = u.wires.get((carrier, 0))
    if not partner_port or partner_port[1] != 0:
        return None
    partner = partner_port[0]
    if partner not in u.agents or carrier == roles['receiver'] or \
       u.agents[carrier] not in SYMS or u.agents[partner] not in SYMS or u.agents[roles['receiver']] not in SYMS:
        return None
    return {'carrier_node': carrier, 'carrier_symbol': u.agents[carrier],
            'gate_attached_aux': port, 'partner_node': partner,
            'partner_symbol': u.agents[partner],
            'native_pair': list(sorted((carrier, partner))),
            'partner_was_initial': partner in {n for n, _ in cp['initial_state']['agents']},
            'carrier_was_initial': carrier in {n for n, _ in cp['initial_state']['agents']},
            'pre_release_state_hash': digest(u.state())}


def apply_intervention(u, cp, signature, mode):
    """Host intervention at an archived native post-decoding checkpoint."""
    r, obs = cp['roles']['receiver'], cp['observed_port']
    c, partner = signature['carrier_node'], signature['partner_node']
    action = {'kind': 'host_intervention', 'mode': mode, 'changed': False,
              'target': None, 'peer': None, 'old_symbol': None,
              'new_symbol': None, 'wires_before': [], 'wires_after': []}
    if mode == 'none':
        pass
    elif mode in ('cut_carrier', 'cut_output'):
        port = (c, 0) if mode == 'cut_carrier' else (r, obs)
        peer = sever(u, port)
        action.update(changed=peer is not None, target=list(port),
                      peer=list(peer) if peer else None)
    elif mode in ('flip_carrier', 'flip_partner', 'flip_receiver'):
        agent = {'flip_carrier': c, 'flip_partner': partner, 'flip_receiver': r}[mode]
        old = u.agents[agent]
        if old not in SYMS: raise ValueError('Cannot flip epsilon agent')
        new = SYMS[1 - SYMS.index(old)]
        u.agents[agent] = new
        u.validate()
        action.update(changed=True, target=[agent], old_symbol=old, new_symbol=new)
    elif mode == 'swap_carrier_aux':
        a, b = (c, 1), (c, 2)
        pa, pb = u.wires.get(a), u.wires.get(b)
        if pa is not None: sever(u, a)
        if pb is not None: sever(u, b)
        if pa is not None: u.connect(b, pa)
        if pb is not None: u.connect(a, pb)
        action.update(changed=pa is not None or pb is not None,
                      target=list(a), wires_before=[list(pa) if pa else None, list(pb) if pb else None],
                      wires_after=[list(u.wires[b]) if b in u.wires else None,
                                   list(u.wires[a]) if a in u.wires else None])
    else:
        raise ValueError('Unsupported intervention '+mode)
    action['hash'] = digest(u.state())
    return action


def continue_after(cp, signature, mode='none', *, trace=False, scheduler='min', seed=0):
    u = Universe.from_state(cp['state'])
    action = apply_intervention(u, cp, signature, mode)
    rng = random.Random(seed)
    steps = []
    n, r, obs = cp['roles']['next_gate'], cp['roles']['receiver'], cp['observed_port']
    release_at = None
    release_pair = None
    for i in range(70):
        pairs = u.active_pairs()
        if not pairs: break
        pair = pairs[0] if scheduler == 'min' else pairs[-1] if scheduler == 'max' else rng.choice(pairs)
        rule = u.rewrite(*pair)
        if release_at is None and n in u.agents and (n, 0) not in u.wires:
            release_at = i + 1
            release_pair = list(pair)
        if trace:
            steps.append({'pair': list(pair), 'rule': rule, 'hash': digest(u.state())})
    else:
        raise RuntimeError('G-035 native rewrite horizon exceeded')
    out = {'mode': mode, 'symbol': cp['symbol'], 'initial_output': token(Universe.from_state(cp['initial_state']), (r, obs)),
           'postdecode_output': token(Universe.from_state(cp['state']), (r, obs)),
           'final_output': token(u, (r, obs)),
           'receiver_survives': r in u.agents,
           'receiver_mutable': r in u.agents and port_class(u, r, obs) == 'mutable_auxiliary',
           'gate_survives': n in u.agents,
           'released': n in u.agents and (n, 0) not in u.wires,
           'native_rewrites_after_checkpoint': u.tick - cp['state']['tick'],
           'release_step_after_checkpoint': release_at,
           'release_pair': release_pair,
           'action': action, 'final_hash': digest(u.state()),
           'quiescent': not u.active_pairs()}
    if trace:
        out['events'] = steps
        out['final_state'] = u.state()
    return out


def paired_assay(state, *, kwargs=None, trace=False):
    kwargs = kwargs or {}
    branches = {}
    for symbol in SYMS:
        cp = checkpoint(symbol, initial_override=state, **kwargs)
        if not cp:
            return {'eligible': False, 'reason': 'missing_postdecode_checkpoint'}
        sig = carrier_at_checkpoint(cp)
        if not sig:
            return {'eligible': False, 'reason': 'no_gate_attached_active_carrier'}
        methods = ('none', 'cut_carrier', 'cut_output', 'flip_carrier', 'flip_partner', 'flip_receiver', 'swap_carrier_aux')
        arms = {mode: continue_after(cp, sig, mode, trace=trace,
                                    scheduler=kwargs.get('scheduler', 'min'),
                                    seed=kwargs.get('schedule_seed', 0))
                for mode in methods}
        branches[symbol] = {'signature': sig, 'arms': arms,
                            **({'checkpoint': cp} if trace else {})}
    g, d = (branches[sym] for sym in SYMS)
    primary = [branches[s]['arms']['none'] for s in SYMS]
    valid_binary = (primary[0]['final_output'] != primary[1]['final_output']
        and all(x['receiver_survives'] and x['receiver_mutable']
                and x['released'] and x['initial_output'] != x['final_output'] for x in primary))
    active_necessary = all(not branches[s]['arms']['cut_carrier']['released']
                           and branches[s]['arms']['cut_carrier']['action']['changed'] for s in SYMS)
    passive_not_necessary = all(branches[s]['arms']['cut_output']['released'] for s in SYMS)
    carrier_type_necessary = all(not branches[s]['arms']['flip_carrier']['released'] for s in SYMS)
    branch_differentiation = (g['signature']['gate_attached_aux'] != d['signature']['gate_attached_aux']
                            or g['signature']['carrier_symbol'] != d['signature']['carrier_symbol']
                            or g['signature']['partner_symbol'] != d['signature']['partner_symbol'])
    release_native_via_carrier = all(
       b['signature']['carrier_node'] in b['arms']['none']['release_pair']
       if b['arms']['none']['release_pair'] else False for b in (g, d))
    verdict = {'eligible': True, 'distinct_mutable_binary': valid_binary,
               'active_carrier_necessary_both': active_necessary,
               'passive_output_not_necessary_both': passive_not_necessary,
               'carrier_type_necessary_both': carrier_type_necessary,
               'branch_dependent_carrier_topology': branch_differentiation,
               'carrier_consumption_releases_gate_both': release_native_via_carrier,
               'operational_active_mediation': all((valid_binary, active_necessary, passive_not_necessary,
                                                     branch_differentiation, release_native_via_carrier)),
               'semantic_bit_selective_gate_release_demonstrated': False,
               'branches': branches}
    return verdict


def screen(seed=35035, attempts=3000, examples=3):
    rng = random.Random(seed)
    counts = Counter()
    retained = []
    unique = set()
    for i in range(attempts):
        counts['attempts'] += 1
        method = METHODS[i % len(METHODS)]
        cand = design(rng.randrange(1 << 60), method, i)
        if cand is None: continue
        counts['valid_dormant_designs'] += 1
        try:
            x = paired_assay(cand['state'])
        except (ValueError, RuntimeError, AssertionError):
            counts['invalid_execution'] += 1
            continue
        if not x['eligible']:
            counts['no_active_carrier_two_branches'] += 1
            continue
        counts['active_carrier_two_branches'] += 1
        for prop in ('distinct_mutable_binary', 'active_carrier_necessary_both',
                     'passive_output_not_necessary_both', 'carrier_type_necessary_both',
                     'branch_dependent_carrier_topology', 'carrier_consumption_releases_gate_both',
                     'operational_active_mediation'):
            counts[prop] += int(x[prop])
        if x['operational_active_mediation']:
            unique.add(digest(cand['state']))
            if len(retained) < examples:
                retained.append({'design': cand, 'signature':
                    {s: x['branches'][s]['signature'] for s in SYMS},
                    'outcomes': {s: {mode: a['released'] for mode,a in x['branches'][s]['arms'].items()} for s in SYMS}})
    counts['distinct_labeled_positive_graphs'] = len(unique)
    return {'seed': seed, 'attempts': attempts, 'counts': dict(counts), 'examples': retained,
            'scope': 'Two inherited dormant starting graphs; deterministic biased local wire swaps before any input; candidate evaluation under original six laws; no exhaustive search claim.'}


def robustness(state, relabels=64, random_schedules=12):
    results = Counter();exceptions=[]
    cases = [('relabel', {'relabel_seed': i}) for i in range(relabels)] + \
            [('scheduler', {'scheduler': sch, 'schedule_seed': sd}) for sch,sd in
             [('min', 0), ('max', 0)] + [('random', i) for i in range(random_schedules)]]
    for kind, kw in cases:
        x = paired_assay(state, kwargs=kw)
        results['paired_conditions'] += 1
        if x.get('operational_active_mediation', False):
            results['full_operational_pass'] += 1
        else:
            results['failed_conditions'] += 1
            if len(exceptions) < 5:
                exceptions.append({'kind':kind,'config':kw,'reason':x.get('reason'),
                    'flags':{k:v for k,v in x.items() if isinstance(v,bool)}})
    return {'counts':dict(results),'exceptions':exceptions}


def carrier_creation_provenance(cp, signature):
    """Prove generated node provenance in THIS run, not by cross-branch ID coincidence."""
    u = Universe.from_state(cp['initial_state'])
    r = cp['roles']
    u.agents[r['payload']] = cp['symbol']
    u.connect((r['carrier'], 0), (r['head'], 0))
    carrier = signature['carrier_node']
    if carrier in u.agents:
        return {'origin': 'initial', 'created_by': None}
    for step, ev in enumerate(cp['pre_events'], 1):
        previous = set(u.agents)
        assert u.rewrite(*ev['pair']) == ev['rule']
        if carrier in set(u.agents) - previous:
            return {'origin': 'native_rewrite', 'step': step,
                    'rule': ev['rule'], 'consumed_pair': ev['pair']}
    raise AssertionError('Carrier has no valid production history')


def no_input_control(state):
    u = Universe.from_state(state)
    roles = checkpoint('gamma', initial_override=state)['roles']
    gate = roles['next_gate']
    return {'native_active_pairs': [list(p) for p in u.active_pairs()],
            'successor_locked': (gate,0) in u.wires,
            'successor_survives': gate in u.agents,
            'state_sha256': digest(u.state())}


def archive():
    state = original_states()['g033_mutable_witness']
    x = paired_assay(state, trace=True)
    assert x['operational_active_mediation'] and x['carrier_type_necessary_both']
    for symbol in SYMS:
        b = x['branches'][symbol]
        b['creation_provenance'] = carrier_creation_provenance(b['checkpoint'], b['signature'])
    return {'starting_graph': state, 'starting_graph_sha256': digest(state),
            'no_input_control': no_input_control(state), 'arms': x['branches'],
            'verdict': {k: v for k,v in x.items() if k != 'branches'}}


def replay_arm(cp, signature, arm):
    """Independently replay packet preparation, every pre-checkpoint native step,
    exactly one labeled host control, then the archived native continuation."""
    u = Universe.from_state(cp['initial_state'])
    roles = cp['roles']
    u.agents[roles['payload']] = cp['symbol'] # HOST input preparation
    u.connect((roles['carrier'],0), (roles['head'],0)) # HOST spatial contact
    assert u.state() == cp['attached_state']
    for ev in cp['pre_events']:
        assert u.rewrite(*ev['pair']) == ev['rule']
        assert digest(u.state()) == ev['hash']
    assert u.state() == cp['state']
    assert digest(u.state()) == cp['checkpoint_hash']
    action = apply_intervention(u, cp, signature, arm['mode'])
    assert action == arm['action']
    for ev in arm['events']:
        assert u.rewrite(*ev['pair']) == ev['rule']
        assert digest(u.state()) == ev['hash']
    assert u.state() == arm['final_state']
    assert digest(u.state()) == arm['final_hash']
    return len(cp['pre_events']) + len(arm['events'])


def generate(attempts=3000):
    state = original_states()['g033_mutable_witness']
    a = archive()
    r = {'experiment': 'G-035',
         'objective': 'Branch-dependent active-carrier mediation after native decoding',
         'founding_kernel_sha256': hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),
         'archive': a,
         'robustness': robustness(state),
         'searches': [screen(35035, attempts), screen(35036, attempts)],
         'limitations': [
           'The observed output wire remains a passive leaf; cutting it does not stop release.',
           'The gate opens after either bit. Branch-dependent native paths are not a demonstration of a bit-conditioned yes/no gate.',
           'Newly created agents with the same numeric ID in different branches are NOT asserted to be the same physical agent.',
           'External packet preparation and contact and all interventions are host actions.',
           'The circuit is one-use and preconstructed; two-message arbitrary-word operation is not established.']}
    r['objective_met_operational'] = bool(a['verdict']['operational_active_mediation'])
    r['semantic_control_proved'] = False
    return r


def verify(path, *, full=False):
    saved = json.loads(Path(path).read_text())
    assert saved['founding_kernel_sha256'] == KERNEL_SHA
    assert digest(saved['archive']['starting_graph']) == saved['archive']['starting_graph_sha256']
    assert saved['archive']['no_input_control'] == no_input_control(saved['archive']['starting_graph'])
    native = 0
    histories = 0
    for sym in SYMS:
        b = saved['archive']['arms'][sym]
        assert b['creation_provenance'] == carrier_creation_provenance(b['checkpoint'], b['signature'])
        for arm in b['arms'].values():
            native += replay_arm(b['checkpoint'], b['signature'], arm)
            histories += 1
    stats = {'histories_replayed':histories, 'native_rewrites_replayed_including_repeated_prefixes':native,
             'baseline_witness_verified': paired_assay(saved['archive']['starting_graph'])['operational_active_mediation']}
    if full:
        assert saved == generate(saved['searches'][0]['attempts'])
        stats['independent_complete_numeric_recomputation'] = True
    return stats


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=('run','verify'))
    p.add_argument('--attempts',type=int,default=3000)
    p.add_argument('--report',default='g035_results.json')
    p.add_argument('--full',action='store_true')
    args = p.parse_args()
    if args.mode == 'run':
        out = generate(args.attempts)
        (ROOT / args.report).write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
        print(json.dumps({'objective_met_operational':out['objective_met_operational'],
                          'search_counts':[x['counts'] for x in out['searches']]},indent=2))
    else:
        print(json.dumps(verify(ROOT/args.report,full=args.full),indent=2,sort_keys=True))

if __name__ == '__main__':
    main()
