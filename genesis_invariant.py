"""G-009: label-equivariant experimental contact physics and functional recovery screen.

The six G-001 rewrite rules are left unchanged. Additional stochastic physical
marks belong to ports, not node ID numbers. Relabeling node IDs *while carrying
marks, spatial coordinates and interface anchors along* yields the same laws.
Resource supply, damage, and functional assays are external experiments.
"""
from __future__ import annotations
import argparse, hashlib, json, random, sqlite3
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from genesis_kernel import Universe, ARITY, canonical, digest
from genesis_explorer import random_net
from genesis_resilience import clone, apply_intervention
from genesis_contact import ContactWorld
from genesis_recovery import components
from genesis_functional import available_ports, response_map
from genesis_exchange import evaluate_candidate

SYMBOLS=('gamma','delta','epsilon')
Port=tuple[int,int]

def h(*xs:Any)->str:
    return hashlib.sha256(canonical(xs).encode()).hexdigest()

@dataclass
class MarkedWorld:
    """Random physical port identifiers transport through node relabelings.

    Independent marks are part of the physical microstate, unlike internal node
    integer IDs. Tie-breaking samples a random priority from the marks. This
    gives *equivariance under renaming the IDs*, not a privileged contact rule.
    """
    u: Universe
    marks: dict[Port,str]
    locations: dict[int,int]
    seed: int = 0
    cells: int = 7
    mobility: int = 0
    contact_enabled: bool = True
    epoch: int = 0
    rewrites: int = 0
    contacts: int = 0
    supplies: int = 0

    @classmethod
    def start(cls, base: Universe, seed:int, *,cells:int=7, mobility:int=0, enabled:bool=True):
        u=clone(base)
        # Assign independent random physical labels once, then carry them
        # through all comparisons. They do not encode or rank numeric IDs.
        rng=random.Random(seed ^ 0x9B139F)
        marks={(n,p):f'{rng.getrandbits(128):032x}' for n in sorted(u.agents)
               for p in range(ARITY[u.agents[n]]+1)}
        locations={n:0 for n in u.agents}
        v=cls(u,marks,locations,seed,cells,mobility,enabled)
        v.validate()
        return v

    def validate(self):
        self.u.validate()
        expected={(n,p) for n,s in self.u.agents.items() for p in range(ARITY[s]+1)}
        if set(self.marks)!=expected or len(set(self.marks.values()))!=len(self.marks):
            raise AssertionError('Missing or duplicate physical port tags')
        if set(self.locations)!=set(self.u.agents) or any(not (0<=p<self.cells) for p in self.locations.values()):
            raise AssertionError('Invalid physical positions')
        if any(len({self.locations[n] for n in group})!=1 for group in components(self.u)):
            raise AssertionError('Wired components must occupy same site')
        if self.mobility not in (0,1) or self.cells<2:raise AssertionError('Invalid geometry')

    def state(self):
        return {'format':'genesis-marked-contact-0.9','base':self.u.state(),
                'marks':[[n,p,t] for (n,p),t in sorted(self.marks.items())],
                'locations':[[n,p] for n,p in sorted(self.locations.items())],
                'seed':self.seed,'cells':self.cells,'mobility':self.mobility,
                'contact_enabled':self.contact_enabled,'epoch':self.epoch,
                'rewrites':self.rewrites,'contacts':self.contacts,'supplies':self.supplies}

    @classmethod
    def from_state(cls,s):
        if s.get('format')!='genesis-marked-contact-0.9':raise ValueError('Wrong G-009 format')
        x=cls(Universe.from_state(s['base']),{(n,p):t for n,p,t in s['marks']},
              dict(s['locations']),s['seed'],s['cells'],s['mobility'],
              s['contact_enabled'],s['epoch'],s['rewrites'],s['contacts'],s['supplies'])
        x.validate();return x

    def relabel(self, seed:int):
        ids=sorted(self.u.agents); shuffled=ids[:]
        random.Random(seed).shuffle(shuffled); mapping=dict(zip(ids,shuffled))
        u=Universe(capacity=self.u.capacity, fuel=self.u.fuel, tick=self.u.tick,
                   next_id=self.u.next_id)
        u.agents={mapping[n]:v for n,v in self.u.agents.items()}
        for a,b in self.u.wires.items():
            if a<b:u.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
        x=MarkedWorld(u,{(mapping[n],p):t for (n,p),t in self.marks.items()},
                      {mapping[n]:loc for n,loc in self.locations.items()},
                      self.seed,self.cells,self.mobility,self.contact_enabled,
                      self.epoch,self.rewrites,self.contacts,self.supplies)
        x.validate();return x,mapping

    def structural_signature(self):
        # Intentionally ID-free invariant: port physical tags / wire endpoints.
        return {'nodes':sorted((s,tuple(self.marks[n,p] for p in range(ARITY[s]+1)),self.locations[n])
                               for n,s in self.u.agents.items()),
                'edges':sorted(tuple(sorted((self.marks[a],self.marks[b])))
                               for a,b in self.u.wires.items() if self.marks[a]<self.marks[b]),
                'fuel':self.u.fuel,'tick':self.u.tick,'epoch':self.epoch,
                'contacts':self.contacts,'rewrites':self.rewrites,'supplies':self.supplies}

    def supply(self, symbol:str):
        if symbol not in SYMBOLS:raise ValueError(symbol)
        n=self.u.new_agent(symbol)
        for p in range(ARITY[symbol]+1):self.marks[n,p]=h('supply',self.seed,self.supplies,p)
        self.locations[n]=0; self.supplies+=1;self.validate()
        return {'action':'supply','symbol':symbol,'node':n}

    def encounter(self):
        if self.u.fuel<=0:raise RuntimeError('Fuel exhausted')
        if self.mobility:
            for group in components(self.u):
                keys=sorted(t for (n,p),t in self.marks.items() if n in group)
                drift=int(h('drift',self.seed,self.epoch,keys)[:16],16)%3-1
                loc=(self.locations[group[0]]+drift)%self.cells
                for n in group:self.locations[n]=loc
        cidx={n:i for i,g in enumerate(components(self.u)) for n in g}
        ports=available_ports(self.u)
        cand=[(a,b) for idx,a in enumerate(ports) for b in ports[idx+1:]
              if cidx[a[0]]!=cidx[b[0]] and self.locations[a[0]]==self.locations[b[0]]]
        edge=None
        if self.contact_enabled and cand:
            a,b=min(cand,key=lambda ab:h('contact',self.seed,self.epoch,
                                        *sorted((self.marks[ab[0]],self.marks[ab[1]]))))
            self.u.connect(a,b);edge=[list(a),list(b)];self.contacts+=1
        self.epoch+=1;self.u.fuel-=1;self.u.tick+=1
        self.validate();return {'action':'encounter','edge':edge}

    def active_pair(self):
        pairs=self.u.active_pairs()
        if not pairs:return None
        return min(pairs,key=lambda ab:h('rewrite-choice',self.seed,self.rewrites,
                                         *sorted((self.marks[ab[0],0],self.marks[ab[1],0]))))

    def rewrite(self, pair=None):
        if pair is None:pair=self.active_pair()
        if pair is None:return None
        a,b=pair
        if not self.u.wires.get((a,0))==(b,0):raise ValueError('Not an active pair')
        parents=sorted(self.marks[n,p] for n in (a,b) for p in range(ARITY[self.u.agents[n]]+1))
        old=set(self.u.agents)
        site=self.locations[a]
        rule=self.u.rewrite(a,b)
        new_ids=sorted(set(self.u.agents)-old)
        for n in list(set(self.locations)-set(self.u.agents)):
            del self.locations[n]
        for pp in [pp for pp in self.marks if pp[0] not in self.u.agents]:del self.marks[pp]
        for idx,n in enumerate(new_ids):
            self.locations[n]=site
            for p in range(ARITY[self.u.agents[n]]+1):
                self.marks[n,p]=h('birth',self.seed,self.rewrites,parents,idx,p)
        self.rewrites+=1;self.validate()
        return {'action':'rewrite','pair':[a,b],'rule':rule}


def snapshot_assay(u:Universe, inp:Port, out:Port, horizon:int=32):
    if inp not in available_ports(u) or out not in available_ports(u):return None
    results={}
    for scheduler in ('min','max'):
        resp=response_map(u,inp,out,steps=horizon,scheduler=scheduler)
        results[scheduler]=[resp[s]['output_at_stop'][0]=='lost' for s in ('gamma','delta','epsilon')]
    return results


def probe_recovery(base:Universe, inp:Port,out:Port, *,remove:int,material:str,
                   pulses:int, markseed:int, window:int=12, horizon:int=32,
                   contact:bool=True, relabel_seed:int|None=None,
                   trace:bool=False)->dict:
    damaged=apply_intervention(base,{'kind':'remove_node','node':remove})
    x=MarkedWorld.start(damaged,markseed,enabled=contact)
    if relabel_seed is not None:
        x,ids=x.relabel(relabel_seed)
        inp=(ids[inp[0]],inp[1]);out=(ids[out[0]],out[1])
    record=[]; cross_count=0; origin={n:1 for n in x.u.agents}
    for pulse in range(pulses):
        supply=x.supply(material);origin[supply['node']]=2
        contact_ev=x.encounter()
        steps=0
        for _ in range(window):
            pair=x.active_pair()
            if pair is None or x.u.fuel<1:break
            a,b=pair; mixed=origin[a]|origin[b]
            prev=set(x.u.agents)
            try:ev=x.rewrite(pair)
            except RuntimeError as exc:
                if 'capacity' in str(exc):break
                raise
            for dead in prev-set(x.u.agents):origin.pop(dead)
            for new in set(x.u.agents)-prev:origin[new]=mixed
            cross_count+=mixed==3; steps+=1
        record.append({'supply':supply,'encounter':contact_ev,'rewrites':steps,'agents':len(x.u.agents)})
    functional=snapshot_assay(x.u,inp,out,horizon=horizon)
    result={'remove':remove,'material':material,'pulses':pulses,'markseed':markseed,
            'contact_enabled':contact,'assay':functional,'contacts':x.contacts,
            'resource_mixed_rewrites':cross_count,'final_agents':len(x.u.agents),
            'active_pairs':len(x.u.active_pairs()),'signature':digest(x.structural_signature()),
            'state_hash':digest(x.state()), 'history':record}
    if trace:result['final_state']=x.state()
    return result


def sham_recovery(base:Universe, inp:Port,out:Port, *,remove:int,
                  pulses:int,markseed:int,window:int=12,horizon:int=32)->dict:
    """Contact and rewrite after damage, but no external material supplied."""
    damaged=apply_intervention(base,{'kind':'remove_node','node':remove})
    x=MarkedWorld.start(damaged,markseed)
    history=[]
    for pulse in range(pulses):
        ev=x.encounter();count=0
        for _ in range(window):
            if x.active_pair() is None or x.u.fuel<1:break
            try:x.rewrite()
            except RuntimeError as exc:
                if 'capacity' in str(exc):break
                raise
            count+=1
        history.append({'encounter':ev,'rewrites':count})
    return {'assay':snapshot_assay(x.u,inp,out,horizon),
            'contacts':x.contacts,'history':history,
            'agents':len(x.u.agents),'signature':digest(x.structural_signature())}

class MarkedArchive:
    """Replays every external supply, experimental contact, and native rewrite."""
    def __init__(self,path):
        self.db=sqlite3.connect(str(path))
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS worlds(name TEXT PRIMARY KEY,state TEXT NOT NULL);
           CREATE TABLE IF NOT EXISTS events(name TEXT NOT NULL,seq INTEGER NOT NULL,
             event TEXT NOT NULL,state_hash TEXT NOT NULL,prev TEXT NOT NULL,chain TEXT NOT NULL,
             PRIMARY KEY(name,seq));''')
    def __enter__(self):return self
    def __exit__(self,*args):self.db.close()
    @staticmethod
    def checksum(prev,sh,event):return digest({'prev':prev,'state_hash':sh,'event':event})
    @staticmethod
    def apply(x,event):
        if event['action']=='supply':return x.supply(event['symbol'])
        if event['action']=='encounter':return x.encounter()
        if event['action']=='rewrite':return x.rewrite(tuple(event['pair']))
        raise ValueError('Invalid event')
    def initialize(self,name,x):
        payload={'action':'initialize','state':x.state()}; sh=digest(x.state())
        ch=self.checksum('GENESIS',sh,payload)
        with self.db:
            self.db.execute('INSERT INTO worlds VALUES (?,?)',(name,canonical(x.state())))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                            (name,0,canonical(payload),sh,'GENESIS',ch))
    def commit(self,name,x,event):
        row=self.db.execute('SELECT state FROM worlds WHERE name=?',(name,)).fetchone()
        last=self.db.execute('SELECT seq,chain FROM events WHERE name=? ORDER BY seq DESC LIMIT 1',(name,)).fetchone()
        if row is None or last is None:raise KeyError(name)
        computed=MarkedWorld.from_state(json.loads(row[0]))
        action=self.apply(computed,event)
        if action!=event or computed.state()!=x.state():raise AssertionError('Forged or stale transition')
        sh=digest(computed.state()); ch=self.checksum(last[1],sh,event)
        with self.db:
            self.db.execute('UPDATE worlds SET state=? WHERE name=?',(canonical(computed.state()),name))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',
                            (name,last[0]+1,canonical(event),sh,last[1],ch))
    def verify(self,name):
        rows=self.db.execute('SELECT seq,event,state_hash,prev,chain FROM events WHERE name=? ORDER BY seq',(name,)).fetchall()
        if not rows:raise KeyError(name)
        prev='GENESIS';x=None
        for order,(seq,js,sh,previous,chain) in enumerate(rows):
            if seq!=order or previous!=prev:raise AssertionError('Broken chain order')
            ev=json.loads(js)
            if order==0:
                if ev.get('action')!='initialize':raise AssertionError('Missing genesis')
                x=MarkedWorld.from_state(ev['state'])
            elif self.apply(x,ev)!=ev:raise AssertionError('Forged event')
            if digest(x.state())!=sh or self.checksum(previous,sh,ev)!=chain:
                raise AssertionError('Archive history tampered')
            prev=chain
        world=self.db.execute('SELECT state FROM worlds WHERE name=?',(name,)).fetchone()
        if not world or canonical(x.state())!=world[0]:raise AssertionError('Stale archive world')
        return {'verified':True,'events':len(rows),'contacts':x.contacts,
                'rewrites':x.rewrites,'supplies':x.supplies,
                'final_hash':digest(x.state())}


def archived_witness(db,*, seed:int=12):
    base=seed_141();damaged=apply_intervention(base,{'kind':'remove_node','node':5})
    output={}
    with MarkedArchive(db) as archive:
        for name,symbol,enabled in (('sham',None,True),('supplied','epsilon',True),
                                    ('isolated','epsilon',False)):
            x=MarkedWorld.start(damaged,seed,enabled=enabled)
            archive.initialize(name,x)
            phases=[]
            for step in range(2 if symbol else 1):
                if symbol:
                    ev=x.supply(symbol);archive.commit(name,x,ev)
                ev=x.encounter();archive.commit(name,x,ev)
                rewrites=0
                for i in range(12):
                    if x.active_pair() is None:break
                    ev=x.rewrite();archive.commit(name,x,ev);rewrites+=1
                phases.append({'contacts':x.contacts,'rewrites':rewrites})
            output[name]={'assay':snapshot_assay(x.u,(2,0),(8,2)),
                          'history':phases,'archive':archive.verify(name)}
    return output


def seed_141():
    return random_net(141,n_agents=8,capacity=256,fuel=500,open_probability=.35)


def screen(*,marks:int=16,windows:int=12,pulse_limit:int=3):
    base=seed_141();inp=(2,0);out=(8,2)
    reference=snapshot_assay(base,inp,out)
    critical=[]
    for node in sorted(set(base.agents)-{inp[0],out[0]}):
        u=apply_intervention(base,{'kind':'remove_node','node':node})
        damaged=snapshot_assay(u,inp,out)
        if damaged is not None and damaged!=reference:critical.append({'node':node,'assay':damaged})
    rows=[]
    for condition in critical:
        for material in SYMBOLS:
            for pulses in range(1,pulse_limit+1):
                for seed in range(marks):
                    treatment=probe_recovery(base,inp,out,remove=condition['node'],
                            material=material,pulses=pulses,markseed=seed,window=windows)
                    ctrl=probe_recovery(base,inp,out,remove=condition['node'],
                            material=material,pulses=pulses,markseed=seed,window=windows,contact=False)
                    sham=sham_recovery(base,inp,out,remove=condition['node'],
                            pulses=pulses,markseed=seed,window=windows)
                    apparent=(treatment['assay']==reference and ctrl['assay']!=reference and
                              treatment['contacts']>0 and treatment['resource_mixed_rewrites']>0)
                    success=apparent and sham['assay']!=reference
                    rows.append({'damage':condition['node'],'material':material,'pulses':pulses,
                                 'markseed':seed,'treatment_assay':treatment['assay'],
                                 'control_assay':ctrl['assay'],'sham_assay':sham['assay'],
                                 'apparent_recovery':apparent,'contacts':treatment['contacts'],
                                 'mixed_rewrites':treatment['resource_mixed_rewrites'],
                                 'restored':success})
    return {'experiment':'G-009 / ID-independent contact and functional recovery',
            'physics':'Original six interaction-combinator rewrites unchanged; experimental marked contact',
            'protocol':{'source_seed':141,'input':list(inp),'output':list(out),
                        'mark_seeds':marks,'window':windows,'max_pulses':pulse_limit,
                        'assay_horizon':32,'materials':list(SYMBOLS)},
            'reference_assay':reference,'critical_damage':critical,
            'counts':{'trials':len(rows),'contacts':sum(x['contacts'] for x in rows),
                      'material_participation':sum(x['mixed_rewrites']>0 for x in rows),
                      'apparent_restorations':sum(x['apparent_recovery'] for x in rows),
                      'sham_matched':sum(x['sham_assay']==reference for x in rows),
                      'resource_dependent_restorations':sum(x['restored'] for x in rows),
                      'functional_matches_with_contact':sum(x['treatment_assay']==reference and x['contacts']>0 for x in rows)},
            'restorations':[x for x in rows if x['restored']],
            'apparent_rows':[x for x in rows if x['apparent_recovery']],
            'trials':rows}


def relabel_experiment(*,seeds:int=64):
    base=seed_141(); damage=apply_intervention(base,{'kind':'remove_node','node':1})
    x=MarkedWorld.start(damage,19)
    out=[]
    for i in range(seeds):
        y,mp=x.relabel(i)
        for obj in (x,y):
            obj.supply('epsilon');obj.encounter()
            for _ in range(12):
                if obj.active_pair() is None:break
                obj.rewrite()
        out.append({'seed':i,'match':x.structural_signature()==y.structural_signature()})
        x=MarkedWorld.start(damage,19)
    return {'total':seeds,'exact_matches':sum(v['match'] for v in out), 'failures':[x for x in out if not x['match']]}


def holdout(*,start:int=16, stop:int=256,pulses:int=2,damage:int=5):
    """Independent stochastic port-mark holdout after selecting the damaged witness."""
    base=seed_141();inp=(2,0);out=(8,2)
    reference=snapshot_assay(base,inp,out)
    counts={}
    for sym in SYMBOLS:
        stats=Counter()
        for seed in range(start,stop):
            treat=probe_recovery(base,inp,out,remove=damage,material=sym,pulses=pulses,markseed=seed)
            closed=probe_recovery(base,inp,out,remove=damage,material=sym,pulses=pulses,markseed=seed,contact=False)
            sham=sham_recovery(base,inp,out,remove=damage,pulses=pulses,markseed=seed)
            apparent=(treat['assay']==reference and closed['assay']!=reference and
                      treat['contacts']>0 and treat['resource_mixed_rewrites']>0)
            stats['apparent_resource_recovery']+=int(apparent)
            stats['sham_recovery']+=int(sham['assay']==reference)
            stats['resource_dependent_recovery']+=int(apparent and sham['assay']!=reference)
        counts[sym]=dict(stats)
    return {'start_seed':start,'stop_seed_exclusive':stop,'damage_node':damage,
            'pulses':pulses,'trials':(stop-start)*len(SYMBOLS),
            'by_resource':counts}


def verify_result(doc):
    p=doc['search']['protocol']
    expected=screen(marks=p['mark_seeds'],windows=p['window'],pulse_limit=p['max_pulses'])
    if expected!=doc['search']:raise AssertionError('G-009 search evidence changed')
    relabel=relabel_experiment(seeds=doc['relabel']['total'])
    if relabel!=doc['relabel']:raise AssertionError('G-009 relabel evidence changed')
    if holdout()!=doc['holdout']:raise AssertionError('G-009 holdout changed')
    return {'verified':True,'trials':expected['counts']['trials'],
            'resource_dependent_restorations':expected['counts']['resource_dependent_restorations'],'relabels':relabel['exact_matches']}


def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='command',required=True)
    run=sub.add_parser('experiment');run.add_argument('--report',default='invariant_report.json');
    run.add_argument('--marks',type=int,default=16);run.add_argument('--window',type=int,default=12)
    run.add_argument('--pulses',type=int,default=3);run.add_argument('--relabels',type=int,default=64)
    run.add_argument('--db',default='invariant_world.sqlite')
    v=sub.add_parser('verify');v.add_argument('--report',default='invariant_report.json');v.add_argument('--db',default='invariant_world.sqlite')
    args=parser.parse_args()
    if args.command=='experiment':
        if Path(args.report).exists() or Path(args.db).exists():raise FileExistsError('Artifact already exists')
        doc={'search':screen(marks=args.marks,windows=args.window,pulse_limit=args.pulses),
             'relabel':relabel_experiment(seeds=args.relabels),
             'holdout':holdout(),
             'witness_archive':archived_witness(args.db)}
        doc['checksum']=digest({k:v for k,v in doc.items() if k!='checksum'})
        Path(args.report).write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        print('SEARCH',canonical(doc['search']['counts']))
        print('RELABEL',canonical(doc['relabel']))
        print('HOLDOUT',canonical(doc['holdout']))
        print('ARCHIVE',canonical({k:v['archive'] for k,v in doc['witness_archive'].items()}))
        print('REPORT',args.report)
    else:
        doc=json.loads(Path(args.report).read_text())
        if doc['checksum']!=digest({k:v for k,v in doc.items() if k!='checksum'}):raise AssertionError('Checksum failed')
        result=verify_result(doc)
        with MarkedArchive(args.db) as archive:
            for name,item in doc['witness_archive'].items():
                if archive.verify(name)!=item['archive']:
                    raise AssertionError('Witness archive mismatched')
        print('VERIFY',canonical(result))
if __name__=='__main__':main()
