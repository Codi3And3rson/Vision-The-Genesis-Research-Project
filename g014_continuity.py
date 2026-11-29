"""Genesis G-014: pre-verified functional injury and a finite recycling hypothesis.

This file DOES NOT change genesis_kernel.py or any earlier physics. The
environmental collector acts on isolated nodes at site 2, without inspecting
functions, anchors, labels, or ancestry. Recycling is an additional *candidate*
environmental law, not a property of the original interaction combinators.

No neural model, organism, energy creation or repair operation is implemented.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from genesis_invariant import MarkedWorld, seed_141, h, snapshot_assay
from genesis_bridge import BridgeWorld, INPUT, OUTPUT
from genesis_ecology import EcologyWorld, REFERENCE, MATERIALS
from genesis_kernel import ARITY, digest, canonical
from genesis_recovery import components
from genesis_resilience import apply_intervention


def drop_node(w: EcologyWorld, node: int) -> dict:
    """External experimental removal, not a new native rewrite."""
    x = w.physical
    old_symbol = x.u.agents[node]
    port_mark = x.marks[node, 0]
    ancestry = w.ancestry[node]
    x.u = apply_intervention(x.u, {'kind': 'remove_node', 'node': node})
    for port in tuple(x.marks):
        if port[0] == node:
            del x.marks[port]
    del x.locations[node]
    del w.ancestry[node]
    w.validate()
    return {'symbol': old_symbol, 'mark': port_mark, 'ancestry': ancestry}


class CycleWorld:
    def __init__(self, ecology: EcologyWorld, *, inventory, initial_stock: int,
                 recycle: bool, reissue: bool, interval: int, damage: int, source_seed: int,
                 released=0, collected=0, recycled_releases=0, energy=80,
                 energy_spent=0, injuries=None):
        self.ecology = ecology
        self.inventory = [tuple(x) for x in inventory]  # symbol, is_recycled
        self.initial_stock = initial_stock
        self.recycle = bool(recycle)
        self.reissue = bool(reissue)
        self.interval = interval
        self.damage = damage
        self.source_seed = source_seed
        self.released = released
        self.collected = collected
        self.recycled_releases = recycled_releases
        self.energy = energy
        self.energy_spent = energy_spent
        self.injuries = [dict(i) for i in (injuries or [])]
        self.validate()

    @classmethod
    def start(cls, damage: int, seed: int, *, starting=8, stock=12,
              contact=True, recycle=True, reissue=True, interval=3):
        if damage not in (1, 3, 4, 5):
            raise ValueError('Only prevalidated critical injury locations supported')
        if starting < 0 or stock < 0 or starting + stock > 48:
            raise ValueError('Material stock outside the pre-registered range')
        base = seed_141()
        x = MarkedWorld.start(base, seed, cells=3, mobility=0, enabled=contact)
        x.__class__ = BridgeWorld
        x.u.capacity = 96
        # The placement pre-exists the injury. Wired components may span sites.
        separated = apply_intervention(base, {'kind': 'remove_node', 'node': damage})
        groups = components(separated)
        for group in groups:
            site = 0 if INPUT[0] in group else 2 if OUTPUT[0] in group else 1
            for n in group:
                x.locations[n] = site
        x.locations[damage] = 1
        ancestry = {n: 1 for n in x.u.agents}
        for j in range(starting):
            symbol = MATERIALS[j % 3]
            new = x.supply(symbol)['node']
            x.locations[new] = int(h('g014-start-location', seed, j)[:8], 16) % 3
            ancestry[new] = 2
        x.validate()
        ecology = EcologyWorld(x, ancestry, microseed=seed, source_damage=damage,
                               initialized_resources=starting)
        pre = ecology.assay()
        if pre != REFERENCE:
            raise AssertionError('Pre-injury reference was not working')
        deleted = drop_node(ecology, damage)
        post = ecology.assay()
        if post == REFERENCE:
            raise AssertionError('Selected injury did not abolish function')
        injury = {'epoch': 0, 'pre_functional': True, 'loss_confirmed': True,
                  'before': pre, 'after': post, 'removed': deleted}
        inventory = [(MATERIALS[j % 3], False) for j in range(stock)]
        return cls(ecology, inventory=inventory, initial_stock=stock,
                   recycle=recycle, reissue=reissue, interval=interval, damage=damage,
                   source_seed=seed, injuries=[injury])

    def validate(self):
        self.ecology.validate()
        if self.interval < 1 or self.energy < 0 or self.energy_spent < 0:
            raise AssertionError('Invalid energy or release interval')
        if self.collected < 0 or self.released < 0 or self.initial_stock < 0:
            raise AssertionError('Invalid inventory ledger')
        if self.initial_stock + self.collected != self.released + len(self.inventory):
            raise AssertionError('Material ledger discrepancy')
        if self.energy + self.energy_spent != 80:
            raise AssertionError('Environmental energy was created or lost')
        if any(symbol not in MATERIALS or not isinstance(recycled, bool)
               for symbol, recycled in self.inventory):
            raise AssertionError('Invalid reservoir contents')
        if self.recycled_releases > self.released:
            raise AssertionError('Invalid recycling counter')

    def state(self):
        return {'format': 'genesis-g014-cycles-1', 'ecology': self.ecology.state(),
                'inventory': [list(x) for x in self.inventory],
                'initial_stock': self.initial_stock, 'recycle': self.recycle,
                'reissue': self.reissue,
                'interval': self.interval, 'damage': self.damage,
                'source_seed': self.source_seed,
                'released': self.released, 'collected': self.collected,
                'recycled_releases': self.recycled_releases,
                'energy': self.energy, 'energy_spent': self.energy_spent,
                'injuries': [dict(x) for x in self.injuries]}

    @classmethod
    def restore(cls, state):
        if state['format'] != 'genesis-g014-cycles-1':
            raise ValueError('Wrong state format')
        return cls(EcologyWorld.from_state(state['ecology']),
                   inventory=state['inventory'], initial_stock=state['initial_stock'],
                   recycle=state['recycle'], reissue=state['reissue'], interval=state['interval'],
                   damage=state['damage'], source_seed=state['source_seed'],
                   released=state['released'], collected=state['collected'],
                   recycled_releases=state['recycled_releases'],
                   energy=state['energy'], energy_spent=state['energy_spent'],
                   injuries=state['injuries'])

    def release(self):
        """General source: periodically release an inventoried atom with finite energy."""
        w = self.ecology
        if (w.cycles % self.interval != 0 or not self.inventory or self.energy < 1
                or w.physical.u.fuel < 2 or len(w.physical.u.agents) > 90):
            return None
        idx = int(h('g014-inventory-pick', self.source_seed, w.cycles)[:8], 16) % len(self.inventory)
        symbol, recycled = self.inventory[idx]
        if recycled and not self.reissue:
            return None  # collection-only control: first withheld reissue is the causal fork
        self.inventory.pop(idx)
        node = w.physical.supply(symbol)['node']
        w.physical.locations[node] = int(h('g014-release-site', self.source_seed, w.cycles)[:8], 16) % 3
        w.ancestry[node] = 2
        self.released += 1
        self.recycled_releases += int(recycled)
        self.energy -= 1
        self.energy_spent += 1
        w.physical.u.fuel -= 1
        self.validate()
        return {'symbol': symbol, 'recycled': recycled,
                'mark': w.physical.marks[node, 0]}

    def collect(self):
        """General, topology-only collector of free isolated singletons at site 2.

        No decision uses whether a node contributes to the reference function.
        This external removal/reinsertion hypothesis is NOT a native rewrite.
        """
        if not self.recycle or self.energy < 1:
            return None
        w = self.ecology
        x = w.physical
        candidates = [n for n, typ in x.u.agents.items()
                      if x.locations[n] == 2 and
                      all((n, port) not in x.u.wires for port in range(ARITY[typ] + 1))]
        if not candidates:
            return None
        n = min(candidates, key=lambda k: h('g014-collector-choice', self.source_seed,
                                           w.cycles, x.marks[k, 0]))
        material = drop_node(w, n)
        self.inventory.append((material['symbol'], True))
        self.collected += 1
        self.energy -= 1
        self.energy_spent += 1
        self.validate()
        return material

    def later_injury(self):
        """External challenge only when an assay proves function is currently present.

        Test candidate removals using copies. This is intentionally an
        adversarial experimenter, NOT a node/organism selecting its repair.
        """
        w = self.ecology
        before = w.assay()
        if before != REFERENCE:
            return {'epoch': w.cycles, 'attempted': False,
                    'reason': 'function_not_operating'}
        candidates = sorted((n for n in w.physical.u.agents
                             if n not in (w.inp[0], w.out[0])),
                            key=lambda n: w.physical.marks[n, 0])
        for n in candidates:
            u = apply_intervention(w.physical.u, {'kind': 'remove_node', 'node': n})
            after = snapshot_assay(u, w.inp, w.out, horizon=16)
            if after != REFERENCE:
                removed = drop_node(w, n)
                observed = w.assay()
                if observed != after:
                    raise AssertionError('Injury counterfactual mismatch')
                inj = {'epoch': w.cycles, 'attempted': True,
                       'pre_functional': True, 'loss_confirmed': True,
                       'before': before, 'after': after, 'removed': removed}
                self.injuries.append(inj)
                return inj
        return {'epoch': w.cycles, 'attempted': False,
                'reason': 'no_node_with_functional_effect'}

    def advance(self, rewrites=4, injuries_at=(12, 24)):
        new = self.release()
        physics = self.ecology.advance(rewrites)
        returned = self.collect()
        injury = self.later_injury() if self.ecology.cycles in injuries_at else None
        self.validate()
        return {'epoch': self.ecology.cycles, 'released': new,
                'physics': physics, 'collected': returned, 'injury': injury,
                'state_hash': digest(self.state())}

    def metrics(self):
        return {'epoch': self.ecology.cycles, 'assay': self.ecology.assay(),
                'contacts': self.ecology.physical.contacts,
                'native_rewrites': self.ecology.native_rewrites,
                'mixed_rewrites': self.ecology.mixed_rewrites,
                'active_pairs': len(self.ecology.physical.u.active_pairs()),
                'nodes': len(self.ecology.physical.u.agents),
                'released': self.released, 'collected': self.collected,
                'recycled_releases': self.recycled_releases,
                'stock_left': len(self.inventory), 'energy_left': self.energy,
                'injuries': len(self.injuries), 'hash': digest(self.state())}


def trial(damage, seed, *, starting=8, stock=12, contact=True, recycle=True, reissue=True,
          epochs=32, interval=3, record=False, injuries_at=(12, 24)):
    w = CycleWorld.start(damage, seed, starting=starting, stock=stock,
                         contact=contact, recycle=recycle, reissue=reissue, interval=interval)
    initial = w.state()
    checkpoints = []
    trace = []
    active_epochs = 0
    check_at = {0, 4, 8, 12, 16, 20, 24, epochs}
    def sample():
        m = w.metrics()
        return {'epoch': w.ecology.cycles, 'functional': m['assay'] == REFERENCE,
                'assay': m['assay'], 'active': m['active_pairs'] > 0,
                'native_rewrites': m['native_rewrites'],
                'mixed_rewrites': m['mixed_rewrites'], 'contacts': m['contacts'],
                'recycled_releases': m['recycled_releases'],
                'collected': m['collected']}
    checkpoints.append(sample())
    for _ in range(epochs):
        event = w.advance(injuries_at=injuries_at)
        active_epochs += int(bool(event['physics'].get('rewrites')))
        if record:
            trace.append(event)
        if w.ecology.cycles in check_at:
            checkpoints.append(sample())
    after = [s for s in checkpoints[1:] if s['functional']]
    recovered_after_reissue = any(s['recycled_releases'] > 0 for s in after)
    consecutive = any(a['functional'] and b['functional']
                      for a, b in zip(checkpoints[1:], checkpoints[2:]))
    later_losses = [i for i in w.injuries if i['epoch'] > 0 and i['loss_confirmed']]
    result = {'damage': damage, 'seed': seed, 'starting': starting,
              'stock': stock, 'contact': contact, 'recycle': recycle, 'reissue': reissue,
              'epochs': epochs, 'interval': interval,
              'checkpoints': checkpoints, 'active_epochs': active_epochs,
              'recovered': bool(after), 'recovery_after_recycled_release': recovered_after_reissue,
              'consecutive_function': consecutive,
              'functional_at_end': checkpoints[-1]['functional'],
              'verified_initial_loss': w.injuries[0]['loss_confirmed'],
              'later_verified_losses': len(later_losses),
              'recovery_events': len(after), 'metrics': w.metrics(),
              'injuries': [dict(i) for i in w.injuries]}
    if record:
        result.update(initial_state=initial, events=trace, final_state=w.state())
    return result


def screen(start=0, seeds=16, damages=(1, 5), epochs=32):
    rows = []
    for damage in damages:
        for seed in range(start, start + seeds):
            p = {'epochs': epochs}
            treated = trial(damage, seed, **p)
            no_recycle = trial(damage, seed, recycle=False, **p)
            no_reissue = trial(damage, seed, reissue=False, **p)
            no_contact = trial(damage, seed, contact=False, **p)
            no_material = trial(damage, seed, starting=0, stock=0,
                                recycle=False, **p)
            strict = (treated['recovery_after_recycled_release']
                      and not no_reissue['recovered']
                      and not no_recycle['recovered']
                      and not no_contact['recovered']
                      and not no_material['recovered'])
            bridge_only = (treated['recovered'] and not no_contact['recovered']
                           and not no_material['recovered'])
            rows.append({'damage': damage, 'seed': seed,
                         'treatment_recovered': treated['recovered'],
                         'no_recycle_recovered': no_recycle['recovered'],
                         'no_reissue_recovered': no_reissue['recovered'],
                         'treatment_recovery_after_reissue': treated['recovery_after_recycled_release'],
                         'no_contact_recovered': no_contact['recovered'],
                         'no_material_recovered': no_material['recovered'],
                         'treatment_consecutive': treated['consecutive_function'],
                         'treatment_end_function': treated['functional_at_end'],
                         'treatment_later_losses': treated['later_verified_losses'],
                         'treatment_recovery_checkpoints': treated['recovery_events'],
                         'treatment_rewrites': treated['metrics']['native_rewrites'],
                         'no_recycle_rewrites': no_recycle['metrics']['native_rewrites'],
                         'treatment_contacts': treated['metrics']['contacts'],
                         'treatment_collected': treated['metrics']['collected'],
                         'treatment_recycled_releases': treated['metrics']['recycled_releases'],
                         'strict_recycling_assisted': strict,
                         'contact_correlated_candidate': bridge_only})
    total = lambda col: sum(r[col] for r in rows)
    summary = {'conditions': len(rows), 'world_runs': len(rows) * 5,
               'verified_initial_losses': len(rows) * 5,
               'functional_restoration_treatment': total('treatment_recovered'),
               'functional_restoration_no_recycle': total('no_recycle_recovered'),
               'functional_restoration_no_reissue': total('no_reissue_recovered'),
               'restorations_after_reissue': total('treatment_recovery_after_reissue'),
               'functional_restoration_no_contact': total('no_contact_recovered'),
               'functional_restoration_no_material': total('no_material_recovered'),
               'restoration_contact_correlated_candidates': total('contact_correlated_candidate'),
               'restoration_recycling_assisted': total('strict_recycling_assisted'),
               'treatment_consecutive_function': total('treatment_consecutive'),
               'treatment_function_at_end': total('treatment_end_function'),
               'treatment_later_verified_losses': total('treatment_later_losses'),
               'total_collected': total('treatment_collected'),
               'total_recycled_releases': total('treatment_recycled_releases'),
               'total_native_rewrites_treatment': total('treatment_rewrites'),
               'total_native_rewrites_no_recycle': total('no_recycle_rewrites')}
    return {'parameters': {'start': start, 'seeds': seeds, 'damages': list(damages),
                           'epochs': epochs}, 'summary': summary, 'rows': rows}


def verify_witness(p):
    w = CycleWorld.restore(p['initial_state'])
    for event in p['events']:
        if w.advance() != event:
            raise AssertionError('Witness transition differs from lawful execution')
    if w.state() != p['final_state'] or w.metrics() != p['metrics']:
        raise AssertionError('Final witness state differs')
    return {'verified': True, 'events': len(p['events']), 'hash': digest(w.state())}


def save(path, obj):
    Path(path).write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


def experiment():
    a = screen(0, 32, damages=(1, 3, 4, 5))
    b = screen(64, 32, damages=(1, 3, 4, 5))
    save('g014_exploration.json', a)
    save('g014_holdout.json', b)
    cases = {'treatment': {}, 'no_reissue': {'reissue': False},
             'no_recycle': {'recycle': False},
             'no_material': {'starting': 0, 'stock': 0, 'recycle': False}}
    for label, params in cases.items():
        witness = trial(1, 30, record=True, **params)
        save('g014_' + label + '_witness.json', witness)
        print('WITNESS', label, canonical(verify_witness(witness)))
    print('EXPLORATION', canonical(a['summary']))
    print('HOLDOUT', canonical(b['summary']))


def verify():
    evidence = {}
    for name in ('exploration', 'holdout'):
        record = json.loads(Path('g014_' + name + '.json').read_text())
        p = record['parameters']
        computed = screen(p['start'], p['seeds'], tuple(p['damages']), p['epochs'])
        if record != computed:
            raise AssertionError(name + ' numerical evidence differs')
        evidence[name] = computed['summary']
    for label in ('treatment', 'no_reissue', 'no_recycle', 'no_material'):
        witness = json.loads(Path('g014_' + label + '_witness.json').read_text())
        evidence[label + '_witness'] = verify_witness(witness)
    t = json.loads(Path('g014_treatment_witness.json').read_text())
    n = json.loads(Path('g014_no_reissue_witness.json').read_text())
    if not (t['recovered'] and n['recovered'] and
            not t['recovery_after_recycled_release'] and
            not n['recovery_after_recycled_release']):
        raise AssertionError('Causal counterexample no longer holds')
    return evidence

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('experiment', 'verify'))
    args = parser.parse_args()
    if args.action == 'experiment':
        experiment()
    else:
        print('VERIFIED', canonical(verify()))
