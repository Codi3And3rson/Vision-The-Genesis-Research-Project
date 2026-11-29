"""GENESIS G-008: pulse-driven resource integration without special life rules.

The untouched G-001 rewrite laws operate after a separate experimental G-006
contact law. Two identical externally supplied symbols arrive in both H0 and H1;
H1 alone can form contact edges. The resource provenance labels are *observational*
and do not influence rewrites. Measurements distinguish a transient response from
self-sustaining assimilation, functional recovery, or reproduction.
"""
from __future__ import annotations
import argparse
import json
import random
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any
from genesis_kernel import Universe, ARITY, canonical, digest
from genesis_contact import ContactWorld
from genesis_explorer import random_net
from genesis_functional import available_ports
from genesis_recovery import components
from genesis_resilience import clone
from genesis_exchange import choose_pair

SYMBOLS = ('gamma','delta','epsilon')
ROOT_HASHES = ('genesis_kernel.py','genesis_contact.py')


def base_world(seed: int, nodes: int = 8, open_probability:float=.4) -> Universe:
    return random_net(seed,n_agents=nodes,capacity=256,fuel=300,open_probability=open_probability)


class PulseArchive:
    """Independent hash-chain replay of supply, encounter, and native rewrite.

    Supply is an explicitly external experiment event and never a new law.
    """
    def __init__(self, path: str|Path):
        self.db=sqlite3.connect(str(path))
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS worlds (name TEXT PRIMARY KEY, state_json TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events (name TEXT NOT NULL, seq INTEGER NOT NULL,
          event_json TEXT NOT NULL, state_hash TEXT NOT NULL,
          previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
          PRIMARY KEY(name,seq));''')
    def __enter__(self): return self
    def __exit__(self,*args): self.db.close()
    @staticmethod
    def chain(previous, state_hash, action):
        return digest({'previous':previous,'state':state_hash,'action':action})
    @staticmethod
    def apply(w: ContactWorld, event: dict) -> dict:
        action=event['action']
        if action=='supply':
            symbol=event['symbol']
            if symbol not in SYMBOLS: raise ValueError('Unsupported supplied symbol')
            n=w.u.new_agent(symbol)
            w.locations[n]=0
            w.validate()
            return {'action':'supply','symbol':symbol,'node':n,'site':0}
        if action=='encounter': return w.encounter()
        if action=='rewrite': return w.rewrite(event['pair'])
        raise ValueError('Unknown action')
    def initialize(self, name, w):
        w.validate(); state=w.state(); sh=digest(state)
        ev={'action':'initialize','state':state}; h=self.chain('GENESIS',sh,ev)
        with self.db:
            self.db.execute('INSERT INTO worlds VALUES (?,?)',(name,canonical(state)))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',(name,0,canonical(ev),sh,'GENESIS',h))
    def commit(self, name, w, event):
        with self.db:
            s=self.db.execute('SELECT state_json FROM worlds WHERE name=?',(name,)).fetchone()
            last=self.db.execute('SELECT seq,event_hash FROM events WHERE name=? ORDER BY seq DESC LIMIT 1',(name,)).fetchone()
            if s is None or last is None: raise KeyError(name)
            check=ContactWorld.from_state(json.loads(s[0]))
            observed=self.apply(check,event)
            if observed!=event or check.state()!=w.state():
                raise ValueError('Stale or forged experiment event')
            sh=digest(check.state());h=self.chain(last[1],sh,event)
            self.db.execute('UPDATE worlds SET state_json=? WHERE name=?',(canonical(check.state()),name))
            self.db.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',(name,last[0]+1,canonical(event),sh,last[1],h))
    def verify(self, name):
        rows=self.db.execute('SELECT seq,event_json,state_hash,previous_hash,event_hash FROM events WHERE name=? ORDER BY seq',(name,)).fetchall()
        if not rows: raise KeyError(name)
        previous='GENESIS'; w=None
        for idx,(seq,js,sh,prev,eh) in enumerate(rows):
            if idx!=seq or prev!=previous: raise AssertionError('Broken event chain')
            event=json.loads(js)
            if idx==0:
                if event.get('action')!='initialize': raise AssertionError('Missing initial state')
                w=ContactWorld.from_state(event['state'])
            else:
                got=self.apply(w,event)
                if got!=event: raise AssertionError('Forged action')
            if digest(w.state())!=sh or self.chain(prev,sh,event)!=eh:
                raise AssertionError('Event mismatch')
            previous=eh
        row=self.db.execute('SELECT state_json FROM worlds WHERE name=?',(name,)).fetchone()
        if row is None or canonical(w.state())!=row[0]: raise AssertionError('Final world diverges')
        return {'verified':True,'events':len(rows),'ticks':w.u.tick,
                'agents':len(w.u.agents),'contacts':w.contacts,
                'final_state_hash':digest(w.state())}


def trial(base: Universe, symbol: str, contact:bool, *,
          pulses: int=2, window: int=24, scheduler:str='min',
          scheduler_seed:int=19, archive:PulseArchive|None=None,
          name:str|None=None, detailed:bool=False) -> dict[str,Any]:
    if symbol not in SYMBOLS: raise ValueError('Invalid resource')
    if pulses<1 or window<1: raise ValueError('Invalid protocol')
    if scheduler not in ('min','max','random'):raise ValueError('Invalid scheduler')
    w=ContactWorld(clone(base),{n:0 for n in base.agents},seed=7,cells=7,
                   contact_enabled=contact,mobility=0)
    w.u.capacity=256;w.u.fuel=300
    w.validate()
    original_ids=set(base.agents)
    # target = 1, external resource = 2, inherited from both = 3.
    origins={n:1 for n in original_ids}
    rng=random.Random(scheduler_seed)
    if archive:
        if not name:raise ValueError('Archive name required')
        archive.initialize(name,w)
    phases=[];cross_rewrites=0;resource_rewrites=0;max_agents=len(w.u.agents)
    events=[]
    for pulse in range(pulses):
        id_=w.u.new_agent(symbol)
        w.locations[id_]=0
        origins[id_]=2
        supply={'action':'supply','symbol':symbol,'node':id_,'site':0}
        if archive:archive.commit(name,w,supply)
        encounter=w.encounter()
        if archive:archive.commit(name,w,encounter)
        phase_mix=0;phase_res=0;count=0
        for j in range(window):
            pairs=w.u.active_pairs()
            if not pairs or not w.u.fuel: break
            a,b=choose_pair(pairs,scheduler,rng)
            parent_origin=origins[a]|origins[b]
            old=set(w.u.agents)
            try:
                action=w.rewrite([a,b])
            except RuntimeError as e:
                if 'capacity' in str(e) or 'slots' in str(e):break
                raise
            after=set(w.u.agents)
            for dead in old-after:origins.pop(dead)
            for born in after-old:origins[born]=parent_origin
            if parent_origin&2:phase_res+=1;resource_rewrites+=1
            if parent_origin==3:phase_mix+=1;cross_rewrites+=1
            max_agents=max(max_agents,len(w.u.agents))
            count+=1
            if archive:archive.commit(name,w,action)
            if detailed:
                events.append({'pulse':pulse+1,'step':count,'action':action,
                               'origin':parent_origin,'remaining_agents':len(w.u.agents)})
        mixed_nodes={n for n,v in origins.items() if v==3 and n in w.u.agents}
        phases.append({'pulse':pulse+1,'contact_edge':encounter['edge'],
                       'steps':count,'cross_origin_rewrites':phase_mix,
                       'resource_ancestry_rewrites':phase_res,
                       'mixed_descendants':len(mixed_nodes),
                       'agents':len(w.u.agents),'active_pairs':len(w.u.active_pairs()),
                       'available_ports':len(available_ports(w.u))})
    mixed_final={n for n,v in origins.items() if v==3 and n in w.u.agents}
    joined=any(any(n in comp and any(x in original_ids for x in comp)
                   for comp in components(w.u)) for n in mixed_final)
    result={'contact':contact,'symbol':symbol,'scheduler':scheduler,
            'schedule_seed':scheduler_seed,'phases':phases,
            'total_rewrites':sum(x['steps'] for x in phases),
            'cross_origin_rewrites':cross_rewrites,
            'resource_ancestry_rewrites':resource_rewrites,
            'mixed_descendants_final':len(mixed_final),
            'mixed_descendants_join_original':joined,
            'remaining_original_nodes':len(original_ids&set(w.u.agents)),
            'peak_agents':max_agents,'final_agents':len(w.u.agents),
            'final_active_pairs':len(w.u.active_pairs()),
            'contacts':w.contacts,'fuel_remaining':w.u.fuel,
            'final_state_hash':digest(w.state())}
    if detailed: result['rewrite_trace']=events
    return result


def sufficient_signal(ctrl:dict, ext:dict) -> bool:
    """Predeclared *transient* integration candidate, NOT true maintenance."""
    return (ctrl['phases'][1]['steps']==0 and
            ext['phases'][0]['steps']>=5 and
            ext['phases'][1]['steps']>=10 and
            ext['phases'][1]['cross_origin_rewrites']>=2 and
            ext['mixed_descendants_final']>0 and
            ext['peak_agents']<=32 and ext['contacts']==2)


def screen(*, seeds:int=2400,nodes:int=8,window:int=24) -> dict[str,Any]:
    counts=Counter();best=None;top=[]
    for seed in range(seeds):
        counts['generated']+=1
        u=base_world(seed,nodes)
        if len(components(u))!=1 or not available_ports(u):continue
        counts['eligible']+=1
        for symbol in SYMBOLS:
            counts['assays']+=1
            control=trial(u,symbol,False,window=window)
            contact=trial(u,symbol,True,window=window)
            if contact['cross_origin_rewrites']>0: counts['mixed_interaction']+=1
            if contact['mixed_descendants_final']>0: counts['mixed_descendants']+=1
            if contact['total_rewrites']>control['total_rewrites']:counts['extra_rewrites']+=1
            if sufficient_signal(control,contact):
                counts['transient_candidates_min']+=1
                alt=trial(u,symbol,True,window=window,scheduler='max')
                altctrl=trial(u,symbol,False,window=window,scheduler='max')
                if sufficient_signal(altctrl,alt):
                    counts['transient_candidates_min_max']+=1
                    score=(min(contact['phases'][1]['steps'],alt['phases'][1]['steps']),
                           -max(contact['peak_agents'],alt['peak_agents']),
                           min(contact['cross_origin_rewrites'],alt['cross_origin_rewrites']),-seed)
                    entry={'seed':seed,'symbol':symbol,'score':list(score),
                           'control_min':[x['steps'] for x in control['phases']],
                           'contact_min':[x['steps'] for x in contact['phases']],
                           'contact_max':[x['steps'] for x in alt['phases']]}
                    top.append(entry)
                    if best is None or score>best[0]:best=(score,seed,symbol)
    return {'parameters':{'seeds':seeds,'nodes':nodes,'window':window,'resource_types':list(SYMBOLS)},
            'counts':dict(sorted(counts.items())),'best':{'seed':best[1],'symbol':best[2],
            'score':list(best[0])} if best else None,
            'candidates':sorted(top,key=lambda x:tuple(x['score']),reverse=True)[:24]}


def relabel_world(world:Universe, permutation_seed:int) -> Universe:
    """Rename numerical node identifiers without changing the port graph."""
    ids=sorted(world.agents)
    shuffled=ids[:]
    random.Random(permutation_seed+12345).shuffle(shuffled)
    mapping=dict(zip(ids,shuffled))
    changed=Universe(capacity=world.capacity,fuel=world.fuel,tick=world.tick,
                     next_id=max(shuffled,default=0)+1)
    changed.agents={mapping[n]:sym for n,sym in world.agents.items()}
    for a,b in world.wires.items():
        if a<b:changed.connect((mapping[a[0]],a[1]),(mapping[b[0]],b[1]))
    changed.validate()
    return changed


def relabel_holdout(world:Universe,symbol:str,*,window:int,checks:int=64)->dict:
    """Probes ID-based contact choice bias, not independent natural worlds."""
    runs=[]
    for index in range(checks):
        renumbered=relabel_world(world,index)
        baseline=trial(renumbered,symbol,False,window=window)
        contact=trial(renumbered,symbol,True,window=window)
        runs.append({'permutation_seed':index,
                     'control_steps':[p['steps'] for p in baseline['phases']],
                     'contact_steps':[p['steps'] for p in contact['phases']],
                     'candidate':sufficient_signal(baseline,contact)})
    return {'runs':runs,'positive':sum(row['candidate'] for row in runs),
            'total':len(runs)}


def build_report(*,seeds:int=2400,window:int=24,db:str|Path|None=None) -> dict[str,Any]:
    search=screen(seeds=seeds,window=window)
    if search['best'] is None: raise RuntimeError('No bounded repeated-pulse candidate; do not claim discovery')
    selected=search['best'];u=base_world(selected['seed'])
    arms={};checks={}
    archive=PulseArchive(db) if db else None
    try:
        for enabled in (False,True):
            for symbol in SYMBOLS:
                key=('contact-' if enabled else 'closed-')+symbol
                arms[key]=trial(u,symbol,enabled,window=window,detailed=True,
                               archive=archive,name=key if archive else None)
                if archive:checks[key]=archive.verify(key)
    finally:
        if archive:archive.__exit__(None,None,None)
    min_result=arms['contact-'+selected['symbol']]
    max_result=trial(u,selected['symbol'],True,window=window,scheduler='max')
    max_ctrl=trial(u,selected['symbol'],False,window=window,scheduler='max')
    random_schedules=[]
    for s in range(32):
        c=trial(u,selected['symbol'],False,window=window,scheduler='random',scheduler_seed=s)
        e=trial(u,selected['symbol'],True,window=window,scheduler='random',scheduler_seed=s)
        random_schedules.append({'seed':s,'control_steps':[v['steps'] for v in c['phases']],
                                 'contact_steps':[v['steps'] for v in e['phases']],
                                 'transient_candidate':sufficient_signal(c,e),
                                 'contacts':e['contacts'],'peak_agents':e['peak_agents']})
    long_pulses={}
    for symbol in SYMBOLS:
        for enabled in (False,True):
            key=('contact-' if enabled else 'closed-')+symbol
            long_pulses[key]=trial(u,symbol,enabled,pulses=8,window=window)
    report={'experiment':'GENESIS G-008 / externally pulsed resource-driven interaction',
            'physics':'G-001 six interaction combinator rules untouched; G-006 contact is a separate hypothesis',
            'protocol':'Target is connected eight-agent graph, two externally supplied identical symbols, with one generic colocation encounter and up to 24 native rewrites after each supply. Same resource addition, schedule and fuel in contact/closed controls.',
            'search':search,'selected_source_state':u.state(),
            'selected_source_hash':digest(u.state()),'arms':arms,
            'alternate_schedule':{'contact':max_result,'closed':max_ctrl,
                                  'candidate':sufficient_signal(max_ctrl,max_result)},
            'random_schedule_holdout':random_schedules,
            'id_relabel_holdout':relabel_holdout(u,selected['symbol'],window=window),
            'eight_pulse_stress':long_pulses,
            'archive_verification':checks,
            'limitations':[
                'Resource supply and colocation are imposed by the research harness, not autonomous behavior.',
                'One ordinary contact per pulse uses G-006 hypothesized physics with ID-biased port selection.',
                'Mixed lineage labels are observational provenance, not molecular identity or inherited genomes.',
                'Native rewrites require externally supplied fuel; virtual graph growth is not free physical resources.',
                'Finite extra rewrites and surviving mixed-origin nodes DO NOT prove useful function, metabolism, regeneration, self-maintenance or reproduction.',
                'Witness selected from finite seeded search; seed-selection bias and scheduler dependence are documented.',
                'No demonstration that the original input/output function lost after critical deletion has been restored.'
            ]}
    report['manifest_hash']=digest(report)
    return report


def verify_report(report:dict, db:str|Path|None) -> dict:
    manifest=report.get('manifest_hash')
    if manifest!=digest({k:v for k,v in report.items() if k!='manifest_hash'}):
        raise AssertionError('Manifest mismatch')
    rerun=build_report(seeds=report['search']['parameters']['seeds'],
                       window=report['search']['parameters']['window'])
    # Stored checks reflect archived event histories; otherwise exact determinism.
    a={k:v for k,v in report.items() if k!='archive_verification'}
    b={k:v for k,v in rerun.items() if k!='archive_verification'}
    b['manifest_hash']=a['manifest_hash']
    if a!=b:raise AssertionError('Independent experiment recomputation differs')
    if report['archive_verification']:
        if db is None: raise ValueError('Archive database required')
        with PulseArchive(db) as archive:
            for name, expected in report['archive_verification'].items():
                if archive.verify(name)!=expected:
                    raise AssertionError('Archive diverges: '+name)
    return {'verified':True,'selected':report['search']['best'],
            'archives':len(report['archive_verification']),
            'manifest_hash':manifest}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=('experiment','verify'))
    p.add_argument('--seeds',type=int,default=2400)
    p.add_argument('--window',type=int,default=24)
    p.add_argument('--db',default='assimilation_world.sqlite')
    p.add_argument('--report',default='assimilation_report.json')
    args=p.parse_args()
    if args.command=='experiment':
        for path in (args.report,args.db):
            if Path(path).exists():raise FileExistsError('Refusing to overwrite evidence: '+str(path))
        report=build_report(seeds=args.seeds,window=args.window,db=args.db)
        Path(args.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        print('SCREEN',canonical(report['search']['counts']))
        print('SELECTED',canonical(report['search']['best']))
        print('HOLDOUT',canonical({'random_scheduler_positive':sum(x['transient_candidate'] for x in report['random_schedule_holdout']),
                                  'random_scheduler_count':len(report['random_schedule_holdout'])}))
        print('ID_RELABEL',canonical({'positive':report['id_relabel_holdout']['positive'], 'total':report['id_relabel_holdout']['total']}))
        print('ARCHIVES',canonical(report['archive_verification']))
        print('REPORT',args.report)
    else:
        report=json.loads(Path(args.report).read_text(encoding='utf-8'))
        print('VERIFY',canonical(verify_report(report,args.db)))
if __name__=='__main__':main()
