"""GENESIS G-006: falsifiable comparison of closed interaction nets and a proposed contact physics.

Root interaction-combinator rules are unchanged. H1 adds ONE type-agnostic
contact operation: distinct graph components occupying one lattice cell may
attach an arbitrary eligible pair of free ports. Both arms have identical
component diffusion; H0 simply cannot form contact edges.

All diffusion/contact decisions are deterministic functions of the current
spatial state, epoch, and seed. The replay verifier recalculates each event.
This is a research hypothesis, NOT a proof of natural life or self-repair.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sqlite3
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from genesis_kernel import Universe, ARITY, canonical, digest
from genesis_functional import available_ports
from genesis_explorer import random_net
from genesis_recovery import (INP, OUT, CRITICAL_NODE, components, connected,
                              is_original_function, load_source, safe_assay)
from genesis_resilience import apply_intervention, clone

CHECKPOINTS = (0, 12, 24, 48)


def frozen_hash(obj: Any) -> str:
    return hashlib.sha256(canonical(obj).encode('utf-8')).hexdigest()


def initial_locations(u: Universe, seed: int, cells: int) -> dict[int, int]:
    rng = random.Random(seed ^ 0x614e3)
    return {node: pos for group in components(u)
            for pos in [rng.randrange(cells)] for node in group}


def all_same_location_within_component(u: Universe, where: dict[int,int]) -> bool:
    return all(len({where[n] for n in group}) == 1 for group in components(u))


@dataclass
class ContactWorld:
    u: Universe
    locations: dict[int, int]
    seed: int = 1
    cells: int = 7
    contact_enabled: bool = True
    mobility: int = 1
    epoch: int = 0
    contacts: int = 0

    def validate(self) -> None:
        self.u.validate()
        if self.cells < 2 or self.mobility not in (0, 1) or self.epoch < 0 or self.contacts < 0:
            raise AssertionError('Invalid world geometry or counters')
        if set(self.locations) != set(self.u.agents):
            raise AssertionError('Every node must have one physical position')
        if any(not isinstance(p,int) or not 0 <= p < self.cells for p in self.locations.values()):
            raise AssertionError('Invalid lattice coordinate')
        if not all_same_location_within_component(self.u,self.locations):
            raise AssertionError('Wired components must occupy one cell')

    @classmethod
    def begin(cls, u: Universe, *, seed: int = 1, cells: int = 7,
              contact_enabled: bool = True, mobility: int = 1) -> 'ContactWorld':
        v = clone(u)
        inst = cls(v, initial_locations(v, seed, cells), seed, cells, contact_enabled, mobility)
        inst.validate()
        return inst

    def state(self) -> dict:
        return {'format':'genesis-contact-0.6','base':self.u.state(),
                'locations':[[n, p] for n,p in sorted(self.locations.items())],
                'seed':self.seed,'cells':self.cells,'contact_enabled':self.contact_enabled,
                'mobility':self.mobility,'epoch':self.epoch,'contacts':self.contacts}

    @classmethod
    def from_state(cls, data: dict) -> 'ContactWorld':
        if data.get('format') != 'genesis-contact-0.6':
            raise ValueError('Wrong world state format')
        inst = cls(Universe.from_state(data['base']), {int(n):int(p) for n,p in data['locations']},
                   data['seed'], data['cells'], data['contact_enabled'], data['mobility'],
                   data['epoch'], data['contacts'])
        inst.validate()
        return inst

    def move(self) -> None:
        # A component performs one unbiased local lattice hop.  This is an
        # independently stated *spatial* hypothesis shared by H0 and H1.
        for group in components(self.u):
            salt = {'seed':self.seed,'epoch':self.epoch,'group':min(group)}
            raw = int(frozen_hash(salt)[:16], 16)
            delta = (raw % 3 - 1) * self.mobility
            pos = (self.locations[group[0]] + delta) % self.cells
            for n in group:
                self.locations[n] = pos

    def possible_contacts(self) -> list[tuple[tuple[int,int],tuple[int,int]]]:
        comps = components(self.u)
        comp_index = {node:i for i,group in enumerate(comps) for node in group}
        ports = available_ports(self.u)
        return [(a,b) for i,a in enumerate(ports) for b in ports[i+1:]
                if comp_index[a[0]] != comp_index[b[0]] and
                self.locations[a[0]] == self.locations[b[0]]]

    def encounter(self) -> dict:
        if not self.u.fuel:
            raise RuntimeError('No fuel for encounter')
        self.move()
        candidates = self.possible_contacts()
        edge = None
        if candidates and self.contact_enabled:
            a,b = candidates[0]  # type-neutral, but IDs/port numbers determine ties
            self.u.connect(a,b)
            edge = [list(a),list(b)]
            self.contacts += 1
        self.epoch += 1
        self.u.tick += 1
        self.u.fuel -= 1
        self.validate()
        return {'action':'encounter','edge':edge}

    def rewrite(self, pair: list[int]) -> dict:
        a,b = pair
        if a not in self.u.agents or b not in self.u.agents:
            raise ValueError('Invalid rewrite pair')
        if self.locations[a] != self.locations[b]:
            raise AssertionError('Principal connected nodes must have same location')
        prior_ids = set(self.u.agents)
        site = self.locations[a]
        rule = self.u.rewrite(a,b)  # unchanged canonical laws
        after_ids = set(self.u.agents)
        for removed in prior_ids-after_ids:
            del self.locations[removed]
        for added in after_ids-prior_ids:
            self.locations[added] = site
        self.validate()
        return {'action':'rewrite','pair':list(pair),'rule':rule}

    def step(self) -> list[dict]:
        if not self.u.fuel:
            return []
        records = [self.encounter()]
        pairs = self.u.active_pairs()
        if pairs and self.u.fuel:
            try:
                records.append(self.rewrite(list(pairs[0])))
            except RuntimeError as exc:
                if 'capacity' not in str(exc) and 'slots' not in str(exc):
                    raise
        return records


class ContactArchive:
    """Hash-chained, full-state, independently recomputed event replay."""
    def __init__(self, path: str | Path):
        self.db = sqlite3.connect(str(path))
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS worlds(name TEXT PRIMARY KEY, state_json TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS events(name TEXT NOT NULL, seq INTEGER NOT NULL,
             event_json TEXT NOT NULL, state_hash TEXT NOT NULL,
             previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
             PRIMARY KEY(name,seq));''')

    def __enter__(self): return self
    def __exit__(self,*args): self.db.close()

    @staticmethod
    def hash_event(prev: str, sh: str, payload: dict) -> str:
        return digest({'prev':prev,'state':sh,'event':payload})

    def initialize(self, name: str, world: ContactWorld) -> None:
        world.validate()
        s = world.state()
        h = digest(s)
        payload = {'action':'initialize','state':s}
        evh = self.hash_event('GENESIS',h,payload)
        with self.db:
            self.db.execute('INSERT INTO worlds VALUES (?,?)',(name,canonical(s)))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                            (name,0,canonical(payload),h,'GENESIS',evh))

    @staticmethod
    def apply(world: ContactWorld, action: dict) -> dict:
        if action.get('action') == 'encounter':
            return world.encounter()
        if action.get('action') == 'rewrite':
            return world.rewrite(action['pair'])
        raise ValueError('Unknown G-006 transition')

    def commit(self, name: str, target: ContactWorld, action: dict) -> None:
        with self.db:
            row = self.db.execute('SELECT state_json FROM worlds WHERE name=?',(name,)).fetchone()
            last = self.db.execute('SELECT seq,event_hash FROM events WHERE name=? ORDER BY seq DESC LIMIT 1',(name,)).fetchone()
            if row is None or last is None:
                raise KeyError(name)
            computed = ContactWorld.from_state(json.loads(row[0]))
            expected = self.apply(computed,action)
            if action != expected or computed.state() != target.state():
                raise ValueError('Forged or stale G-006 contact/rewrite transition')
            sh = digest(computed.state())
            eh = self.hash_event(last[1],sh,action)
            self.db.execute('UPDATE worlds SET state_json=? WHERE name=?',(canonical(computed.state()),name))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                            (name,last[0]+1,canonical(action),sh,last[1],eh))

    def verify(self, name: str) -> dict:
        rows = self.db.execute('SELECT seq,event_json,state_hash,previous_hash,event_hash FROM events WHERE name=? ORDER BY seq',(name,)).fetchall()
        if not rows: raise KeyError(name)
        last = 'GENESIS'
        state = None
        for seq,(index, js, sh, prev, eh) in enumerate(rows):
            if seq != index or last != prev:
                raise AssertionError('Broken contact event chain')
            event = json.loads(js)
            if self.hash_event(prev,sh,event) != eh:
                raise AssertionError('Contact history hash mismatch')
            if seq==0:
                if event['action'] != 'initialize': raise AssertionError('No initialization')
                state=ContactWorld.from_state(event['state'])
            else:
                expected=self.apply(state,event)
                if event != expected:
                    raise AssertionError('Action cannot be reproduced')
            if digest(state.state()) != sh:
                raise AssertionError('Contact state replay mismatch')
            last=eh
        stored=self.db.execute('SELECT state_json FROM worlds WHERE name=?',(name,)).fetchone()
        if stored is None or json.loads(stored[0])!=state.state():
            raise AssertionError('Archive snapshot differs from lawful replay')
        return {'verified':True,'events':len(rows),'world_ticks':state.u.tick,
                'encounters':state.epoch,'contacts':state.contacts,
                'final_state_hash':digest(state.state())}


def add_unconnected_resource(base: Universe, trial_seed: int, resource_agents: int) -> Universe:
    u=clone(base)
    if resource_agents:
        reservoir=random_net(0x60100+trial_seed,n_agents=resource_agents,
                             capacity=32,fuel=400,open_probability=0.5)
        remap={n:u.new_agent(s) for n,s in sorted(reservoir.agents.items())}
        for a,b in reservoir.wires.items():
            if a<b:
                u.connect((remap[a[0]],a[1]),(remap[b[0]],b[1]))
    u.capacity=256
    u.fuel=400
    u.validate()
    return u


def measure(world: ContactWorld) -> dict:
    u=world.u
    live = INP[0] in u.agents and OUT[0] in u.agents
    profile_now = safe_assay(u) if live else None
    return {'connected_input_output':bool(live and connected(u, INP[0],OUT[0])),
            'input_output_assay_available':bool(profile_now is not None),
            'g004_function': bool(is_original_function(profile_now)),
            'contacts':world.contacts,'agents':len(u.agents),
            'active_pairs':len(u.active_pairs()),'fuel':u.fuel}


def simulate(u: Universe, *, seed:int, resource_agents:int, cells:int=7,
             epochs:int=48, contact:bool=True) -> tuple[dict,ContactWorld]:
    geo=ContactWorld.begin(u,seed=seed,cells=cells,contact_enabled=contact)
    trace=[{'epoch':0,**measure(geo)}]
    for ep in range(1,epochs+1):
        if not geo.u.fuel:break
        geo.step()
        if ep in CHECKPOINTS[1:]:
            trace.append({'epoch':ep,**measure(geo)})
    result={'seed':seed,'resource_agents':resource_agents,'arm':'H1_contact' if contact else 'H0_closed',
            'initial_components':len(components(u)),
            'final_components':len(components(geo.u)),
            'contacts':geo.contacts,
            'trace':trace,
            'ever_functional_at_checkpoints':any(x['g004_function'] for x in trace[1:]),
            'ever_input_output_connected_at_checkpoints':any(x['connected_input_output'] for x in trace[1:]),
            'final_state_hash':digest(geo.state())}
    return result,geo


def run_experiment(source_path: str | Path, *, seeds:int=24,epochs:int=48,
                   cells:int=7, resource_sizes=(0,4)) -> dict:
    if epochs < 48:
        raise ValueError('Epoch count must be >=48 to preserve checkpoints')
    base,source=load_source(source_path)
    injured=apply_intervention(base,{'kind':'remove_node','node':CRITICAL_NODE})
    assert not connected(injured,INP[0],OUT[0])
    pairs=[]
    counts=Counter()
    for size in resource_sizes:
        for seed in range(seeds):
            u=add_unconnected_resource(injured,seed,size)
            assert not connected(u,INP[0],OUT[0])
            ctrl,_=simulate(u,seed=seed,resource_agents=size,cells=cells,epochs=epochs,contact=False)
            ext,_=simulate(u,seed=seed,resource_agents=size,cells=cells,epochs=epochs,contact=True)
            pairs.append({'seed':seed,'resource_agents':size,'closed':ctrl,'contact':ext})
            counts['paired_trials']+=1
            counts['contact_arm_with_new_edges']+=int(ext['contacts']>0)
            counts['closed_arm_new_edges']+=int(ctrl['contacts']>0)
            counts['contact_arm_reconnected_io']+=int(ext['ever_input_output_connected_at_checkpoints'])
            counts['closed_arm_reconnected_io']+=int(ctrl['ever_input_output_connected_at_checkpoints'])
            counts['contact_arm_g004_recovered']+=int(ext['ever_functional_at_checkpoints'])
            counts['closed_arm_g004_recovered']+=int(ctrl['ever_functional_at_checkpoints'])
            counts['total_contact_edges']+=ext['contacts']
    return {'experiment':'GENESIS G-006 / Local contact hypothesis',
            'physics_H0':'Original 3 symbols and 6 rules; spatial diffusion is observed but no contact edges',
            'physics_H1':'Same 3 symbols and 6 rules plus one type-neutral co-location/free-port contact operation',
            'contact_rule':'At each epoch, move each connected component one seeded local step; if distinct components share a cell, connect the lexicographically first available free-port pair; charge one fuel per epoch. Lower node IDs and port numbers break ties; the rule does not inspect symbols, organism labels, function, or repair goals.',
            'source_manifest_hash':source['manifest_hash'],
            'source_state_hash':digest(base.state()),
            'injured_state_hash':digest(injured.state()),
            'parameters':{'seeds_per_resource_group':seeds,'epochs':epochs,'cells':cells,'resource_sizes':list(resource_sizes),'checkpoints':list(CHECKPOINTS)},
            'summary':dict(sorted(counts.items())), 'pairs':pairs,
            'limitations':['H1 is an added hypothetical contact law, not a consequence of Lafont interaction combinators.',
                           'Spatial diffusion is also an experimental environmental assumption, common to both arms.',
                           'The lexical port tie-break can bias the discovered graph; alternative contact schedules remain to test.',
                           'The G-004 assay is a narrow operational readout and does not establish reusable function, organism, or life.',
                           'The numerical search is finite and generated externally, not by autonomous inhabitants.',
                           'New edges can permit contact and native rewrites without demonstrating maintenance, recovery, or reproduction.']}


def stable_archive_witnesses(source_path:str | Path, db_path: str | Path, *,cells:int=7,epochs:int=32) -> dict:
    """Commit every intermediate action rather than only a completed epoch."""
    base,source=load_source(source_path)
    injured=apply_intervention(base,{'kind':'remove_node','node':CRITICAL_NODE})
    witness={}
    with ContactArchive(db_path) as archive:
        for size,seed in [(0,3),(4,3)]:
            for enabled in (False,True):
                name=f"size-{size}-seed-{seed}-"+('contact' if enabled else 'closed')
                u=add_unconnected_resource(injured,seed,size)
                w=ContactWorld.begin(u,seed=seed,cells=cells,contact_enabled=enabled)
                archive.initialize(name,w)
                for _ in range(epochs):
                    if not w.u.fuel:break
                    e=w.encounter()
                    archive.commit(name,w,e)
                    pairs=w.u.active_pairs()
                    if pairs and w.u.fuel:
                        try:
                            e=w.rewrite(list(pairs[0]))
                        except RuntimeError as exc:
                            if 'capacity' in str(exc) or 'slots' in str(exc):
                                continue
                            raise
                        archive.commit(name,w,e)
                witness[name]=archive.verify(name)
    return witness


def verify_report(report:dict, source: str|Path, db_path:str|Path) -> dict:
    h=report.get('manifest_hash')
    if h!=digest({k:v for k,v in report.items() if k!='manifest_hash'}):
        raise AssertionError('Report checksum mismatch')
    base,original=load_source(source)
    if report['source_manifest_hash']!=original['manifest_hash'] or report['source_state_hash']!=digest(base.state()):
        raise AssertionError('Source G-004 witness mismatch')
    params=report['parameters']
    independent=run_experiment(source,seeds=params['seeds_per_resource_group'],
                               epochs=params['epochs'],cells=params['cells'],
                               resource_sizes=tuple(params['resource_sizes']))
    if independent!= {k:v for k,v in report.items() if k not in ('manifest_hash','archive_verification')}:
        raise AssertionError('Experiment did not independently reproduce')
    with ContactArchive(db_path) as archive:
        for name,expected in report['archive_verification'].items():
            if archive.verify(name)!=expected:
                raise AssertionError('Archived contact events failed verification')
    return {'verified':True,'pairs':len(report['pairs']),'archive_worlds':len(report['archive_verification']),
            'manifest_hash':h}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command',choices=('experiment','verify'))
    ap.add_argument('--source',default='functional_report.json')
    ap.add_argument('--report',default='contact_report.json')
    ap.add_argument('--db',default='contact_world.sqlite')
    ap.add_argument('--seeds',type=int,default=24)
    ap.add_argument('--epochs',type=int,default=48)
    ap.add_argument('--cells',type=int,default=7)
    args=ap.parse_args()
    if args.command=='experiment':
        if min(args.seeds,args.epochs,args.cells)<1:raise ValueError('Positive budget required')
        if Path(args.report).exists() or Path(args.db).exists():
            raise FileExistsError('Refusing to overwrite research evidence')
        report=run_experiment(args.source,seeds=args.seeds,epochs=args.epochs,cells=args.cells)
        report['archive_verification']=stable_archive_witnesses(args.source,args.db,cells=args.cells)
        report['manifest_hash']=digest(report)
        Path(args.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        print('SUMMARY',canonical(report['summary']))
        print('ARCHIVE_VERIFY',canonical(report['archive_verification']))
        print('REPORT',args.report)
    else:
        doc=json.loads(Path(args.report).read_text(encoding='utf-8'))
        print('VERIFY',canonical(verify_report(doc,args.source,args.db)))

if __name__=='__main__':main()
