"""G-010: spatial-bridge experiments on the original six combinator rewrites.

An experimental general adjacency-contact operator applies to *any* two
free ports of distinct connected components no farther than one site apart.
Original damaged components start at sites 0 and 2 of a 3-site line;
external resources are placed at site 1. No node-specific repair rule exists.
Port marks choose collision priorities independent of bookkeeping node IDs.

All spatial placement, supply, damage and assay conditions are imposed by the
experimenter; none is an emergent act of an autonomous organism.
"""
from __future__ import annotations
import argparse, json, hashlib, sqlite3, random
from pathlib import Path
from collections import Counter
from typing import Any
from genesis_kernel import Universe, ARITY, canonical, digest
from genesis_invariant import (MarkedWorld, MarkedArchive, seed_141, snapshot_assay, h, SYMBOLS)
from genesis_resilience import apply_intervention, clone
from genesis_recovery import components
from genesis_functional import available_ports

INPUT=(2,0); OUTPUT=(8,2)

class BridgeWorld(MarkedWorld):
    """Spatial graph: local contact has reach 1, rewrites retain original laws.

    Locations label sites of individual nodes; links can span sites after
    contact/rewrite. Connected components need not have one shared site.
    """
    def validate(self):
        self.u.validate()
        expected={(n,p) for n,s in self.u.agents.items() for p in range(ARITY[s]+1)}
        if set(self.marks)!=expected or len(set(self.marks.values()))!=len(self.marks):
            raise AssertionError('Missing or duplicate physical marks')
        if set(self.locations)!=set(self.u.agents) or any(loc not in (0,1,2) for loc in self.locations.values()):
            raise AssertionError('Bad site')
        if self.mobility!=0 or self.cells!=3:
            raise AssertionError('Three-site static contact required')

    @classmethod
    def setup(cls, base: Universe, damage:int, seed:int, *, contact:bool=True):
        damaged=apply_intervention(base,{'kind':'remove_node','node':damage})
        x=MarkedWorld.start(damaged,seed,cells=3,mobility=0,enabled=contact)
        x.__class__=cls
        groups=components(x.u)
        input_group=next(g for g in groups if INPUT[0] in g)
        for group in groups:
            loc=0 if group is input_group else 2
            for n in group:x.locations[n]=loc
        x.validate()
        # All existing input and output must be structurally separated.
        assert next(g for g in groups if OUTPUT[0] in g) is not input_group
        return x

    def supply(self,symbol:str):
        out=super().supply(symbol)
        self.locations[out['node']]=1
        self.validate()
        return out

    def encounter(self):
        if self.u.fuel<=0:raise RuntimeError('Fuel exhausted')
        index={n:i for i,g in enumerate(components(self.u)) for n in g}
        ports=available_ports(self.u)
        candidates=[(a,b) for i,a in enumerate(ports) for b in ports[i+1:]
                    if index[a[0]]!=index[b[0]] and abs(self.locations[a[0]]-self.locations[b[0]])<=1]
        edge=None
        if self.contact_enabled and candidates:
            a,b=min(candidates,key=lambda ab:h('bridge-contact',self.seed,self.epoch,
                                           *sorted((self.marks[ab[0]],self.marks[ab[1]]))))
            self.u.connect(a,b)
            edge=[list(a),list(b)]
            self.contacts+=1
        self.epoch+=1
        self.u.fuel-=1
        self.u.tick+=1
        self.validate()
        return {'action':'encounter','edge':edge}

    def rewrite(self,pair=None):
        if pair is None:pair=self.active_pair()
        if pair is None:return None
        # If two active nodes reside at different sites, new nodes are placed
        # at the nearest of their sites: symmetrical under ID relabeling.
        loc=min(self.locations[pair[0]],self.locations[pair[1]])
        original=set(self.u.agents)
        out=super().rewrite(pair)
        for n in set(self.u.agents)-original:self.locations[n]=loc
        self.validate()
        return out

    def relabel(self,seed:int):
        x,mapping=super().relabel(seed)
        x.__class__=type(self)
        x.validate()
        return x,mapping

    def state(self):
        base=super().state();base['format']='genesis-spatial-bridge-0.10'
        return base

    @classmethod
    def load(cls,state):
        if state.get('format')!='genesis-spatial-bridge-0.10':raise ValueError('Wrong bridge format')
        x=cls(Universe.from_state(state['base']),
              {(n,p):t for n,p,t in state['marks']},
              dict(state['locations']),state['seed'],state['cells'],
              state['mobility'],state['contact_enabled'],state['epoch'],
              state['rewrites'],state['contacts'],state['supplies'])
        x.validate()
        return x


def run_trial(*, damage:int, material:str, seed:int, pulses:int=3, events_per_pulse:int=5,
              steps_per_event:int=8, contact:bool=True, supply:bool=True,
              relabel_seed:int|None=None, trace:bool=False):
    x=BridgeWorld.setup(seed_141(),damage,seed,contact=contact)
    inp,out=INPUT,OUTPUT
    if relabel_seed is not None:
        x,mapping=x.relabel(relabel_seed)
        inp=(mapping[inp[0]],inp[1]);out=(mapping[out[0]],out[1])
    origin={n:1 for n in x.u.agents}
    initial_reach=connected(x.u,inp[0],out[0])
    mixed_rewrites=0; mixed_path=False; activities=[]; events=[]
    for pulse in range(pulses):
        supplied=None
        if supply:
            supplied=x.supply(material); origin[supplied['node']]=2
            if trace:events.append(supplied)
        contacts_before=x.contacts; stepcount=0
        for e in range(events_per_pulse):
            ev=x.encounter()
            if trace:events.append(ev)
            for _ in range(steps_per_event):
                if x.active_pair() is None or x.u.fuel<=0:break
                a,b=x.active_pair()
                previous=set(x.u.agents)
                parents=origin.get(a,1)|origin.get(b,1)
                try:rw=x.rewrite((a,b))
                except RuntimeError as exc:
                    if 'capacity' in str(exc):break
                    raise
                if trace:events.append(rw)
                for dead in previous-set(x.u.agents):origin.pop(dead,None)
                for new in set(x.u.agents)-previous:origin[new]=parents
                mixed_rewrites+=parents==3
                stepcount+=1
        mixed_path |= (connected(x.u,inp[0],out[0]) and
                       any((origin.get(n,1)&2) for n in path(x.u,inp[0],out[0])))
        activities.append({'pulse':pulse+1,'contacts':x.contacts-contacts_before,
                           'rewrites':stepcount,'agents':len(x.u.agents),
                           'connected':connected(x.u,inp[0],out[0])})
    assay=snapshot_assay(x.u,inp,out,horizon=32)
    # Ablation control: remove every surviving material-derived component,
    # then re-test the function, with no further contact permitted.
    material_ids=[n for n,o in origin.items() if (o&2) and n in x.u.agents]
    without_resource=clone(x.u)
    for node in material_ids:
        if node in without_resource.agents and node not in (inp[0],out[0]):
            without_resource=apply_intervention(without_resource,{'kind':'remove_node','node':node})
    ablated_assay=snapshot_assay(without_resource,inp,out,horizon=32)
    # A separate no-new-contact continuation probes whether the recovered
    # response disappears immediately as the network keeps computing.
    future=BridgeWorld.load(x.state())
    for i in range(12):
        if future.u.fuel<=0 or future.active_pair() is None:break
        try:future.rewrite()
        except RuntimeError as exc:
            if 'capacity' in str(exc):break
            raise
    grace_assay=snapshot_assay(future.u,inp,out,horizon=32)
    result={'damage':damage,'material':material,'seed':seed,'pulses':pulses,
            'contact':contact,'supply':supply,'initial_reach':initial_reach,
            'connected':connected(x.u,inp[0],out[0]),'mixed_path':mixed_path,
            'mixed_rewrites':mixed_rewrites,'contacts':x.contacts,'agents':len(x.u.agents),
            'assay':assay, 'ablated_assay':ablated_assay,
            'grace_assay':grace_assay,'material_ids':len(material_ids),
            'activities':activities,'final_hash':digest(x.state()),
            'marked_signature':digest(x.structural_signature())}
    if trace:result['events']=events;result['initial_state']=BridgeWorld.setup(seed_141(),damage,seed,contact=contact).state();result['final_state']=x.state()
    return result


def path(u,src,dst):
    if src not in u.agents or dst not in u.agents:return []
    adj={n:set() for n in u.agents}
    for a,b in u.wires.items():
        adj[a[0]].add(b[0]);adj[b[0]].add(a[0])
    queue=[src];paths={src:[src]}
    for n in queue:
        if n==dst:return paths[n]
        for y in sorted(adj[n]):
            if y not in paths:paths[y]=paths[n]+[y];queue.append(y)
    return []

def connected(u,a,b):return bool(path(u,a,b))

def screen(*,start_seed=0,seeds=48,damages=(1,3,4,5),materials=SYMBOLS,pulses=3):
    reference=snapshot_assay(seed_141(),INPUT,OUTPUT)
    rows=[]
    for damage in damages:
        for material in materials:
            for seed in range(start_seed,start_seed+seeds):
                treatment=run_trial(damage=damage,material=material,seed=seed,pulses=pulses)
                isolated=run_trial(damage=damage,material=material,seed=seed,pulses=pulses,contact=False)
                sham=run_trial(damage=damage,material=material,seed=seed,pulses=pulses,supply=False)
                is_match=treatment['assay']==reference
                necessary=(is_match and treatment['connected'] and treatment['mixed_path']
                           and isolated['assay']!=reference and sham['assay']!=reference
                           and treatment['ablated_assay']!=reference)
                rows.append({'damage':damage,'material':material,'seed':seed,
                             'restored':necessary,'matched':is_match,
                             'connected':treatment['connected'],'mixed_path':treatment['mixed_path'],
                             'contacts':treatment['contacts'],'mixed_rewrites':treatment['mixed_rewrites'],
                             'sham_match':sham['assay']==reference,
                             'isolated_match':isolated['assay']==reference,
                             'ablation_blocks':treatment['ablated_assay']!=reference,
                             'grace_match':treatment['grace_assay']==reference,
                             'treatment_assay':treatment['assay']})
    return {'reference':reference,'parameters':{'start_seed':start_seed,'seeds':seeds,'damages':list(damages),
              'materials':list(materials),'pulses':pulses,'events_per_pulse':5,'steps_per_event':8},
            'counts':{'trials':len(rows),'restored':sum(r['restored'] for r in rows),
                      'matches':sum(r['matched'] for r in rows),
                      'mixed_path':sum(r['mixed_path'] for r in rows),
                      'sham_matches':sum(r['sham_match'] for r in rows),
                      'isolated_matches':sum(r['isolated_match'] for r in rows),
                      'graceful_restorations':sum(r['restored'] and r['grace_match'] for r in rows)},
            'candidates':[r for r in rows if r['restored']],'rows':rows}

class BridgeArchive(MarkedArchive):
    """SQLite hash-chain archive with G-010-specific spatial contact replay."""
    def commit(self,name,x,event):
        row=self.db.execute('SELECT state FROM worlds WHERE name=?',(name,)).fetchone()
        last=self.db.execute('SELECT seq,chain FROM events WHERE name=? ORDER BY seq DESC LIMIT 1',(name,)).fetchone()
        if row is None or last is None:raise KeyError(name)
        computed=BridgeWorld.load(json.loads(row[0]))
        action=self.apply(computed,event)
        if action!=event or computed.state()!=x.state():raise AssertionError('Stale or forged spatial transition')
        sh=digest(computed.state()); chain=self.checksum(last[1],sh,event)
        with self.db:
            self.db.execute('UPDATE worlds SET state=? WHERE name=?',(canonical(computed.state()),name))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                            (name,last[0]+1,canonical(event),sh,last[1],chain))

    def verify(self,name):
        rows=self.db.execute('SELECT seq,event,state_hash,prev,chain FROM events WHERE name=? ORDER BY seq',(name,)).fetchall()
        if not rows:raise KeyError(name)
        prev='GENESIS';x=None
        for i,(seq,raw,sh,previous,chain) in enumerate(rows):
            if seq!=i or previous!=prev:raise AssertionError('Invalid event order')
            ev=json.loads(raw)
            if i==0:
                if ev['action']!='initialize':raise AssertionError('Missing creation event')
                x=BridgeWorld.load(ev['state'])
            elif self.apply(x,ev)!=ev:
                raise AssertionError('Unexpected event effect')
            if digest(x.state())!=sh or self.checksum(prev,sh,ev)!=chain:
                raise AssertionError('Invalid spatial transition hash chain')
            prev=chain
        last=self.db.execute('SELECT state FROM worlds WHERE name=?',(name,)).fetchone()
        if last is None or canonical(x.state())!=last[0]:raise AssertionError('Final world differs')
        return {'verified':True,'events':len(rows),'rewrites':x.rewrites,
                'contacts':x.contacts,'supplies':x.supplies,'final_hash':digest(x.state())}


def write_witnesses(db,*,damage=1,material='gamma',seed=8,pulses=3):
    """Create 3 fully replayable, independent G-010 treatment worlds."""
    results={}
    with BridgeArchive(db) as archive:
        for name,contact,supply in (('supplied',True,True),
                                    ('isolated',False,True),
                                    ('sham',True,False)):
            row=run_trial(damage=damage,material=material,seed=seed,pulses=pulses,
                          contact=contact,supply=supply,trace=True)
            x=BridgeWorld.load(row['initial_state'])
            archive.initialize(name,x)
            for ev in row['events']:
                expected=archive.apply(x,ev)
                if expected!=ev:raise AssertionError('Witness replay differs')
                archive.commit(name,x,ev)
            if x.state()!=row['final_state']:
                raise AssertionError('Witness final state mismatch')
            results[name]={'summary':{k:row[k] for k in ('assay','ablated_assay','grace_assay',
                 'connected','mixed_path','mixed_rewrites','contacts','final_hash')},
                 'archive':archive.verify(name)}
    return results


def verify_witnesses(db,results):
    with BridgeArchive(db) as archive:
        for name,record in results.items():
            if archive.verify(name)!=record['archive']:
                raise AssertionError('Witness evidence altered')
    return {'verified':True,'worlds':len(results)}


def label_checks(*,damage=1,material='gamma',seed=8,count=64):
    base=run_trial(damage=damage,material=material,seed=seed)
    results=[]
    for label in range(count):
        other=run_trial(damage=damage,material=material,seed=seed,relabel_seed=label)
        results.append({'relabel':label,
           'same_physical_graph':other['marked_signature']==base['marked_signature'],
           'same_function':other['assay']==base['assay'],
           'same_contact_count':other['contacts']==base['contacts']})
    return {'total':count,'matches':sum(all(v for k,v in row.items() if k!='relabel') for row in results),
            'failures':[row for row in results if not all(v for k,v in row.items() if k!='relabel')]}


def write_research_manifest(base_path, holdout_path, db, output):
    baseline=json.loads(Path(base_path).read_text());holdout=json.loads(Path(holdout_path).read_text())
    if baseline['sha256']!=digest({k:v for k,v in baseline.items() if k!='sha256'}):
        raise AssertionError('Baseline changed')
    if holdout['sha256']!=digest({k:v for k,v in holdout.items() if k!='sha256'}):
        raise AssertionError('Holdout changed')
    result={'experiment':'G-010: functional bridging across spatial separation',
       'baseline_report':Path(base_path).name,'baseline_sha256':baseline['sha256'],
       'holdout_report':Path(holdout_path).name,'holdout_sha256':holdout['sha256'],
       'physics':'Original 6 rewrites unchanged; experimental adjacency contact in 3-site line',
       'initial_screen':baseline['counts'],'unused_seed_holdout':holdout['counts'],
       'label_check':label_checks(), 'witnesses':write_witnesses(db)}
    result['checksum']=digest(result)
    Path(output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return result


def verify_research_manifest(file,base_report,holdout_report,db):
    doc=json.loads(Path(file).read_text())
    chk=doc['checksum']
    if digest({k:v for k,v in doc.items() if k!='checksum'})!=chk:
        raise AssertionError('Manifest checksum mismatch')
    for fn,label in ((base_report,'baseline_sha256'),(holdout_report,'holdout_sha256')):
        obj=json.loads(Path(fn).read_text())
        if digest({k:v for k,v in obj.items() if k!='sha256'})!=obj['sha256'] or obj['sha256']!=doc[label]:
            raise AssertionError('Trial report altered')
        p=obj['parameters']
        expected=screen(start_seed=p['start_seed'],seeds=p['seeds'],
            damages=tuple(p['damages']),materials=tuple(p['materials']),pulses=p['pulses'])
        if obj!={**expected,'sha256':digest(expected)}:
            raise AssertionError('Trial result not reproducible')
    if doc['label_check']!=label_checks(count=doc['label_check']['total']):
        raise AssertionError('Relabeling test altered')
    verify_witnesses(db,doc['witnesses'])
    return {'verified':True,'initial':doc['initial_screen'],
            'holdout':doc['unused_seed_holdout'],
            'label_checks':doc['label_check']['matches'],
            'witnesses':len(doc['witnesses'])}

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
    e=sub.add_parser('experiment');e.add_argument('--report',default='bridge_report.json');e.add_argument('--seeds',type=int,default=48)
    v=sub.add_parser('verify');v.add_argument('--report',default='bridge_report.json')
    m=sub.add_parser('manifest');m.add_argument('--screen',default='bridge_report.json')
    m.add_argument('--holdout',default='bridge_holdout.json')
    m.add_argument('--db',default='bridge_world.sqlite')
    m.add_argument('--output',default='genesis_0_10_evidence.json')
    q=sub.add_parser('verify-all');q.add_argument('--screen',default='bridge_report.json')
    q.add_argument('--holdout',default='bridge_holdout.json')
    q.add_argument('--db',default='bridge_world.sqlite')
    q.add_argument('--manifest',default='genesis_0_10_evidence.json')
    args=p.parse_args()
    if args.command=='manifest':
        print('MANIFEST',canonical(write_research_manifest(args.screen,args.holdout,args.db,args.output)['initial_screen']))
    elif args.command=='verify-all':
        print('VERIFY_ALL',canonical(verify_research_manifest(args.manifest,args.screen,args.holdout,args.db)))
    elif args.command=='experiment':
        if Path(args.report).exists():raise FileExistsError(args.report)
        doc=screen(seeds=args.seeds);doc['sha256']=digest(doc)
        Path(args.report).write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n')
        print('G010',canonical(doc['counts']))
    else:
        doc=json.loads(Path(args.report).read_text());sh=doc.pop('sha256')
        if digest(doc)!=sh:raise AssertionError('Report checksum incorrect')
        params=doc['parameters'];expected=screen(start_seed=params['start_seed'],seeds=params['seeds'],
            damages=tuple(params['damages']),materials=tuple(params['materials']),pulses=params['pulses'])
        if doc!=expected:raise AssertionError('Replay diverged')
        print('VERIFY',canonical({'verified':True,'trials':expected['counts']['trials'],'restored':expected['counts']['restored']}))

if __name__=='__main__':main()

