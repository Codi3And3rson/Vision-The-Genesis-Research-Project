"""GENESIS G-012: a bounded, autonomous *environmental* diffusion experiment.

The root gamma/delta/epsilon six rewrites remain unchanged. This is a clearly
separate candidate physics: pre-existing free resource structures move by an
ID-independent random walk, may meet adjacent components through the G-010
contact rule, and undergo the original rewrites. Nothing is supplied after
world initialization. No structure senses damage, chooses resources or repairs.

A persistent anchor is an experimental instrument, not an organism. No result
proves a metabolism, life, autonomous resource-seeking, or perpetual motion.
"""
from __future__ import annotations
import argparse, json, random, sqlite3
from pathlib import Path
from typing import Any
from genesis_bridge import BridgeWorld, seed_141, INPUT, OUTPUT
from genesis_invariant import snapshot_assay, h
from genesis_recovery import components
from genesis_kernel import canonical, digest
from g011_reuse import output_observation

MATERIALS=('gamma','delta','epsilon')

class EcologyWorld:
    def __init__(self, physical:BridgeWorld, ancestry:dict[int,int], *, microseed:int,
                 mobility:bool=True, cycles:int=0, mixed_rewrites:int=0, native_rewrites:int=0,
                 initialized_resources:int=0, stranded:int=0, source_damage:int=1,
                 inp:tuple[int,int]=INPUT, out:tuple[int,int]=OUTPUT):
        self.physical=physical; self.ancestry=ancestry; self.microseed=microseed
        self.mobility=bool(mobility); self.cycles=cycles
        self.mixed_rewrites=mixed_rewrites;self.native_rewrites=native_rewrites
        self.initialized_resources=initialized_resources;self.stranded=stranded
        self.source_damage=source_damage;self.inp=tuple(inp);self.out=tuple(out)
        self.validate()

    @classmethod
    def initialize(cls, damage:int, seed:int, *, resources:int=8, contact:bool=True,
                   mobility:bool=True, recipe:str='mixed'):
        if resources<0 or resources>48:raise ValueError('resources outside safe range')
        if recipe not in ('mixed','epsilon','gamma','delta','reverse'):raise ValueError(recipe)
        x=BridgeWorld.setup(seed_141(),damage,seed,contact=contact)
        ancestry={n:1 for n in x.u.agents}
        rng=random.Random(int(h('ecology-initial',seed,resources,recipe)[:16],16))
        for i in range(resources):
            sym=(MATERIALS[i%3] if recipe=='mixed' else
                 MATERIALS[(resources-i-1)%3] if recipe=='reverse' else recipe)
            ev=x.supply(sym)   # Initialization only; no further supplies permitted.
            ancestry[ev['node']]=2
            x.locations[ev['node']]=rng.randrange(3)
        x.validate()
        return cls(x,ancestry,microseed=seed,mobility=mobility,
                   initialized_resources=resources,source_damage=damage)

    @classmethod
    def from_state(cls,s:dict):
        if s['format']!='genesis-resource-ecology-0.12':raise ValueError('format')
        x=BridgeWorld.load(s['physical'])
        return cls(x,{int(n):int(t) for n,t in s['ancestry']},microseed=s['microseed'],
                   mobility=s['mobility'],cycles=s['cycles'],
                   mixed_rewrites=s['mixed_rewrites'],native_rewrites=s['native_rewrites'],
                   initialized_resources=s['initialized_resources'],stranded=s['stranded'],
                   source_damage=s['source_damage'],inp=tuple(s['inp']),out=tuple(s['out']))

    def validate(self):
        self.physical.validate()
        if set(self.ancestry)!=set(self.physical.u.agents):raise AssertionError('ancestry not complete')
        if any(v not in (1,2,3) for v in self.ancestry.values()):raise AssertionError('bad ancestry')
        if min(self.cycles,self.native_rewrites,self.mixed_rewrites,self.initialized_resources,self.stranded)<0:
            raise AssertionError('negative counters')
        if self.mixed_rewrites>self.native_rewrites:raise AssertionError('mixed>native')

    def state(self):
        return {'format':'genesis-resource-ecology-0.12','physical':self.physical.state(),
                'ancestry':[[n,self.ancestry[n]] for n in sorted(self.ancestry)],
                'microseed':self.microseed,'mobility':self.mobility,'cycles':self.cycles,
                'mixed_rewrites':self.mixed_rewrites,'native_rewrites':self.native_rewrites,
                'initialized_resources':self.initialized_resources,'stranded':self.stranded,
                'source_damage':self.source_damage,'inp':list(self.inp),'out':list(self.out)}

    def relabel(self,rename_seed:int):
        x,mapping=self.physical.relabel(rename_seed)
        return type(self)(x,{mapping[n]:a for n,a in self.ancestry.items()},
                 microseed=self.microseed,mobility=self.mobility,cycles=self.cycles,
                 mixed_rewrites=self.mixed_rewrites,native_rewrites=self.native_rewrites,
                 initialized_resources=self.initialized_resources,stranded=self.stranded,
                 source_damage=self.source_damage,inp=(mapping[self.inp[0]],self.inp[1]),
                 out=(mapping[self.out[0]],self.out[1]))

    def diffuse(self):
        """All components move unbiasedly one site at most, independent of node IDs.

        A component may span multiple sites after linking; each member receives
        the same cyclic translation. The 3-site cycle is an external-world
        geometry hypothesis, not the root combinator physics.
        """
        if not self.mobility:return []
        motions=[]
        for group in components(self.physical.u):
            tags=sorted(self.physical.marks[n,p] for n in group
                        for p in range(len([q for q in self.physical.marks if q[0]==n])))
            # sort per-node marks directly; no numerical node IDs in the key.
            raw=int(h('ecology-drift',self.microseed,self.cycles,tags)[:16],16)
            shift=(-1,0,1)[raw%3]
            for n in group:self.physical.locations[n]=(self.physical.locations[n]+shift)%3
            motions.append((tuple(sorted(tags)),shift))
        self.physical.validate()
        return motions

    def advance(self,rewrites_per_cycle:int=4):
        if not 0<=rewrites_per_cycle<=16:raise ValueError('rewrite budget')
        x=self.physical
        if x.u.fuel<=0:return {'stopped':'fuel'}
        before_ids=set(x.u.agents);before_fuel=x.u.fuel
        motions=self.diffuse()
        encounter=x.encounter()
        rewrite_rules=[]
        for _ in range(rewrites_per_cycle):
            pair=x.active_pair()
            if pair is None or x.u.fuel<=0:break
            if len(x.u.agents)>x.u.capacity-4:break
            origin=self.ancestry[pair[0]]|self.ancestry[pair[1]]
            old=set(x.u.agents)
            try:evt=x.rewrite(pair)
            except RuntimeError as exc:
                if 'capacity' in str(exc):break
                raise
            for lost in old-set(x.u.agents):del self.ancestry[lost]
            for added in set(x.u.agents)-old:self.ancestry[added]=origin
            self.native_rewrites+=1
            if origin==3:self.mixed_rewrites+=1
            rewrite_rules.append(evt['rule'])
        self.cycles+=1
        self.validate()
        return {'epoch':self.cycles,'motion_count':len(motions),'contacts':bool(encounter['edge']),
                'rewrites':rewrite_rules,'fuel_spent':before_fuel-x.u.fuel,
                'agents_before':len(before_ids),'agents_after':len(x.u.agents),
                'mixed_rewrites_total':self.mixed_rewrites,
                'active_pairs':len(x.u.active_pairs()),'state_hash':digest(self.state())}

    def assay(self,horizon=16):
        u=self.physical.u
        if self.inp[0] not in u.agents or self.out[0] not in u.agents:return None
        return snapshot_assay(u,self.inp,self.out,horizon=horizon)

    def observation(self):return output_observation(self.physical.u,self.out)

    def metrics(self):
        x=self.physical
        return {'cycles':self.cycles,'agents':len(x.u.agents),'fuel':x.u.fuel,
                'contacts':x.contacts,'native_rewrites':self.native_rewrites,
                'mixed_rewrites':self.mixed_rewrites,
                'resource_derived_nodes':sum(t&2!=0 for t in self.ancestry.values()),
                'ancestry_cross_nodes':sum(t==3 for t in self.ancestry.values()),
                'active_pairs':len(x.u.active_pairs()),'output_present':self.out[0] in x.u.agents,
                'state_hash':digest(self.state())}


def run_one(damage,seed,*,resources=8,contact=True,mobility=True,recipe='mixed',
            cycles=24,rewrites_per_cycle=4,record=False):
    w=EcologyWorld.initialize(damage,seed,resources=resources,contact=contact,
                              mobility=mobility,recipe=recipe)
    initial=w.state()
    snapshots=[];events=[];active_epochs=0
    check_at=sorted(set((0,cycles//4,cycles//2,3*cycles//4,cycles)))
    if 0 in check_at:snapshots.append({'cycle':0,'assay':w.assay(),
                                      'readout':w.observation(),'metrics':w.metrics()})
    for i in range(cycles):
        evt=w.advance(rewrites_per_cycle)
        events.append(evt)
        active_epochs+=int(bool(evt.get('rewrites')))
        if i+1 in check_at:
            snapshots.append({'cycle':i+1,'assay':w.assay(),
                              'readout':w.observation(),'metrics':w.metrics()})
    result={'damage':damage,'seed':seed,'resources':resources,'contact':contact,
            'mobility':mobility,'recipe':recipe,'cycles':cycles,
            'active_epochs':active_epochs,'snapshots':snapshots,'final':w.metrics(),
            'reference_match_intermediate':sum(s['assay']==REFERENCE for s in snapshots[1:-1]),
            'reference_match_final':snapshots[-1]['assay']==REFERENCE,
            'resource_effective':w.mixed_rewrites>0,
            'persistent_function':sum(s['assay']==REFERENCE for s in snapshots[1:])>=3,
            'hash':digest(w.state())}
    if record:result.update(initial=initial,events=events,final_state=w.state())
    return result

REFERENCE=snapshot_assay(seed_141(),INPUT,OUTPUT,horizon=16)


def paired_screen(seed_start=0,seed_count=32,*,damages=(1,3,4,5),resources=8,
                  cycles=24,rewrites_per_cycle=4):
    rows=[]
    for damage in damages:
        for seed in range(seed_start,seed_start+seed_count):
            kw={'resources':resources,'cycles':cycles,'rewrites_per_cycle':rewrites_per_cycle}
            treatment=run_one(damage,seed,**kw)
            empty=run_one(damage,seed,resources=0,cycles=cycles,rewrites_per_cycle=rewrites_per_cycle)
            isolated=run_one(damage,seed,contact=False,**kw)
            still=run_one(damage,seed,mobility=False,**kw)
            causal=(treatment['persistent_function'] and treatment['resource_effective']
                    and not empty['persistent_function'] and not isolated['persistent_function'])
            rows.append({'damage':damage,'seed':seed,'treatment':treatment,
                         'no_resources':empty,'no_contact':isolated,'stationary':still,
                         'causal_persistent':causal})
    summary={'trials':len(rows),'arms':4*len(rows),
             'contacted':sum(r['treatment']['final']['contacts']>0 for r in rows),
             'mixed_rewrite_runs':sum(r['treatment']['resource_effective'] for r in rows),
             'transient_reference_match':sum(any(s['assay']==REFERENCE for s in r['treatment']['snapshots'][1:]) for r in rows),
             'final_reference_match':sum(r['treatment']['reference_match_final'] for r in rows),
             'persistent_function_with_controls':sum(r['causal_persistent'] for r in rows),
             'active_all_four_checkpoints':sum(all(s['metrics']['active_pairs']>0 for s in r['treatment']['snapshots'][1:]) for r in rows),
             'material_ancestry_at_end':sum(r['treatment']['final']['resource_derived_nodes']>0 for r in rows)}
    return {'parameters':{'seed_start':seed_start,'seed_count':seed_count,
                          'damages':list(damages),'resources':resources,'cycles':cycles,
                          'rewrites_per_cycle':rewrites_per_cycle},
            'summary':summary,'rows':rows}

class EcologyArchive:
    """SQLite state and hash-chain replay with independent re-execution."""
    def __init__(self,path):
        self.db=sqlite3.connect(str(path))
        self.db.executescript('CREATE TABLE IF NOT EXISTS worlds(name TEXT PRIMARY KEY, final TEXT NOT NULL);'
             'CREATE TABLE IF NOT EXISTS events(name TEXT NOT NULL, seq INTEGER NOT NULL, payload TEXT NOT NULL,'
             ' prior TEXT NOT NULL, event_hash TEXT NOT NULL, PRIMARY KEY(name,seq));')
    def close(self):self.db.close()
    def initialize(self,name,w):
        s=w.state();payload={'action':'initial','state':s};eh=digest({'prior':'ROOT','payload':payload})
        with self.db:
            self.db.execute('INSERT INTO worlds VALUES(?,?)',(name,canonical(s)))
            self.db.execute('INSERT INTO events VALUES(?,?,?,?,?)',(name,0,canonical(payload),'ROOT',eh))
    def commit_step(self,name,w,rewrites_per_cycle=4):
        row=self.db.execute('SELECT final FROM worlds WHERE name=?',(name,)).fetchone()
        if not row:raise KeyError(name)
        old=EcologyWorld.from_state(json.loads(row[0]))
        evt=old.advance(rewrites_per_cycle)
        if evt!=w.advance(rewrites_per_cycle) or old.state()!=w.state():raise AssertionError('unlawful transition')
        last=self.db.execute('SELECT seq,event_hash FROM events WHERE name=? ORDER BY seq DESC LIMIT 1',(name,)).fetchone()
        pay={'action':'step','budget':rewrites_per_cycle,'result':evt,'state_hash':digest(old.state())}
        eh=digest({'prior':last[1],'payload':pay})
        with self.db:
            self.db.execute('UPDATE worlds SET final=? WHERE name=?',(canonical(old.state()),name))
            self.db.execute('INSERT INTO events VALUES(?,?,?,?,?)',(name,last[0]+1,canonical(pay),last[1],eh))
        return evt
    def verify(self,name):
        rows=self.db.execute('SELECT seq,payload,prior,event_hash FROM events WHERE name=? ORDER BY seq',(name,)).fetchall()
        if not rows:raise KeyError(name)
        prev='ROOT';world=None
        for expected,(seq,payload,prior,ev_hash) in enumerate(rows):
            if expected!=seq or prior!=prev:raise AssertionError('chain sequence broken')
            pay=json.loads(payload)
            if digest({'prior':prior,'payload':pay})!=ev_hash:raise AssertionError('event hash invalid')
            if seq==0:
                if pay['action']!='initial':raise AssertionError('bad initialization')
                world=EcologyWorld.from_state(pay['state'])
            else:
                if pay['action']!='step':raise AssertionError('invalid action')
                got=world.advance(pay['budget'])
                if got!=pay['result'] or digest(world.state())!=pay['state_hash']:
                    raise AssertionError('event not replayable')
            prev=ev_hash
        stored=self.db.execute('SELECT final FROM worlds WHERE name=?',(name,)).fetchone()
        if not stored or json.loads(stored[0])!=world.state():raise AssertionError('snapshot mismatch')
        return {'verified':True,'events':len(rows),'cycles':world.cycles,
                'state_hash':digest(world.state()),'metrics':world.metrics()}


def build_witnesses(db_path,witness_seed=1,damage=1,resources=8,cycles=24):
    if Path(db_path).exists():raise FileExistsError(db_path)
    a=EcologyArchive(db_path);result={}
    try:
        for name,k in [('ecology',{}),('no_resources',{'resources':0}),
                       ('no_contact',{'contact':False}),('stationary',{'mobility':False})]:
            w=EcologyWorld.initialize(damage,witness_seed,**({'resources':resources}|k))
            a.initialize(name,w)
            for _ in range(cycles):a.commit_step(name,w)
            result[name]=a.verify(name)
    finally:a.close()
    return result


def cli():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('experiment');p.add_argument('--seeds',type=int,default=32)
    p.add_argument('--start',type=int,default=0);p.add_argument('--cycles',type=int,default=24)
    p.add_argument('--resources',type=int,default=8);p.add_argument('--report',default='ecology_report.json')
    p.add_argument('--db',default='ecology_world.sqlite')
    v=sub.add_parser('verify');v.add_argument('--report',default='ecology_report.json')
    v.add_argument('--db',default='ecology_world.sqlite')
    args=parser.parse_args()
    if args.command=='experiment':
        if Path(args.report).exists() or Path(args.db).exists():raise FileExistsError('Refusing overwrite')
        doc={'search':paired_screen(args.start,args.seeds,resources=args.resources,cycles=args.cycles),
             'witness':build_witnesses(args.db,cycles=args.cycles,resources=args.resources)}
        doc['checksum']=digest(doc)
        Path(args.report).write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
        print('SUMMARY',canonical(doc['search']['summary']))
        print('WITNESS',canonical({k: {'verified':v['verified'],'cycles':v['cycles']} for k,v in doc['witness'].items()}))
    else:
        doc=json.loads(Path(args.report).read_text())
        sig=doc.pop('checksum')
        if digest(doc)!=sig:raise AssertionError('report checksum mismatched')
        computed=paired_screen(**{'seed_start':doc['search']['parameters']['seed_start'],
               'seed_count':doc['search']['parameters']['seed_count'],
               'damages':tuple(doc['search']['parameters']['damages']),
               'resources':doc['search']['parameters']['resources'],
               'cycles':doc['search']['parameters']['cycles'],
               'rewrites_per_cycle':doc['search']['parameters']['rewrites_per_cycle']})
        if computed!=doc['search']:raise AssertionError('screen differs from recomputation')
        a=EcologyArchive(args.db)
        try:trials={k:a.verify(k) for k in doc['witness']}
        finally:a.close()
        if trials!=doc['witness']:raise AssertionError('witness mismatch')
        print('VERIFY',canonical({'verified':True,'trials':computed['summary']['trials'],'archive_worlds':len(trials)}))

if __name__=='__main__':cli()
