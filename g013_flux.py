"""GENESIS G-013: finite external reservoir with autonomous stochastic release.

Candidate *environmental* physics, not an alteration to the original six
interaction-combinator rewrites. The reservoir release schedule is independent
of graph state and is not an organism, metabolism, repair, or circular economy.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from genesis_ecology import EcologyWorld, REFERENCE, run_one, MATERIALS
from genesis_invariant import h
from genesis_kernel import canonical, digest
from genesis_resilience import apply_intervention


class FluxWorld:
    def __init__(self, world: EcologyWorld, *, reserve: int, starting_reserve: int,
                 flow: bool, interval: int, damage_at=(20, 40), births=0, energy_for_release=0,
                 removals=None):
        self.world=world
        self.reserve=reserve
        self.starting_reserve=starting_reserve
        self.flow=flow
        self.interval=interval
        self.damage_at=tuple(damage_at)
        self.births=births
        self.energy_for_release=energy_for_release
        self.removals=list(removals or [])
        self.validate()

    @classmethod
    def start(cls, damage:int, seed:int, *, reserve=24, starting=8, flow=True,
              contact=True, interval=3, frontload=False, damage_at=(20,40)):
        if reserve<0 or reserve>48 or starting<0 or starting+reserve>48:
            raise ValueError('resource range')
        w=EcologyWorld.initialize(damage,seed,resources=starting+(reserve if frontload else 0),contact=contact)
        w.physical.u.capacity=96  # all comparison arms use the same finite spatial reactor ceiling
        w.validate()
        return cls(w,reserve=0 if frontload else reserve,starting_reserve=reserve,flow=flow,
                   interval=interval,damage_at=damage_at,
                   births=reserve if frontload else 0)

    def validate(self):
        self.world.validate()
        if not (0<=self.reserve<=self.starting_reserve<=48):raise AssertionError('reserve')
        if self.interval<1 or self.births<0:raise AssertionError('flow parameters')
        if self.births+self.reserve>self.starting_reserve:raise AssertionError('material balance')
        if self.energy_for_release<0:raise AssertionError('release energy')

    def state(self):
        return {'format':'genesis-g013-flux-1', 'world':self.world.state(),
                'reserve':self.reserve,'starting_reserve':self.starting_reserve,
                'flow':self.flow,'interval':self.interval,'damage_at':list(self.damage_at),
                'births':self.births,'energy_for_release':self.energy_for_release,
                'removals':[dict(r) for r in self.removals]}

    @classmethod
    def restore(cls,s):
        if s['format']!='genesis-g013-flux-1':raise ValueError('format')
        return cls(EcologyWorld.from_state(s['world']),reserve=s['reserve'],
                   starting_reserve=s['starting_reserve'],flow=s['flow'],interval=s['interval'],
                   damage_at=s['damage_at'],births=s['births'],energy_for_release=s['energy_for_release'],
                   removals=s['removals'])

    def release(self):
        """Stochastic deterministic background environment; no organism decision."""
        w=self.world
        if (not self.flow or self.reserve==0 or w.physical.u.fuel<2 or
            len(w.physical.u.agents)>=w.physical.u.capacity-4):return None
        epoch=w.cycles
        if int(h('g013-ambient-release',w.microseed,epoch)[:8],16)%self.interval!=0:return None
        # Resource identities and locations determined without using agent IDs.
        sym=MATERIALS[int(h('g013-element',w.microseed,epoch)[:8],16)%3]
        pos=int(h('g013-source-location',w.microseed,epoch)[:8],16)%3
        ev=w.physical.supply(sym)
        nid=ev['node']; w.physical.locations[nid]=pos
        w.ancestry[nid]=2
        self.reserve-=1;self.births+=1
        w.physical.u.fuel-=1;self.energy_for_release+=1
        w.validate();self.validate()
        return {'symbol':sym,'location':pos,'mark':w.physical.marks[nid,0]}

    def disturb(self):
        """Externally imposed damage. Only logs genuine *functional* loss if observed."""
        w=self.world;x=w.physical;u=x.u
        eligible=[n for n in u.agents if n not in (w.inp[0],w.out[0])]
        if not eligible:return None
        # Tie-break by stable physical port mark, not by node ID.
        candidates=sorted(eligible,key=lambda n:x.marks[n,0])
        target=candidates[int(h('g013-damage-node',w.microseed,w.cycles)[:8],16)%len(candidates)]
        before=w.assay()
        node_type=u.agents[target]
        mark=x.marks[target,0]
        x.u=apply_intervention(u,{'kind':'remove_node','node':target})
        for port in list(x.marks):
            if port[0]==target:del x.marks[port]
        del x.locations[target];del w.ancestry[target]
        x.validate();w.validate()
        after=w.assay()
        injury={'epoch':w.cycles,'type':node_type,'mark':mark,
                'was_functional':before==REFERENCE,'lost_function':before==REFERENCE and after!=REFERENCE,
                'before':before,'after':after,'resource_ancestry':None}
        self.removals.append(injury)
        return injury

    def advance(self,rewrites=4):
        released=self.release()
        physics=self.world.advance(rewrites)
        injury=self.disturb() if self.world.cycles in self.damage_at else None
        self.validate()
        return {'epoch':self.world.cycles,'released':released,'physics':physics,
                'injury':injury,'reserve':self.reserve,'state_hash':digest(self.state())}

    def stats(self):
        w=self.world
        return {'epochs':w.cycles,'reserve_remaining':self.reserve,
                'reservoir_released':self.births,'release_energy':self.energy_for_release,
                'contacts':w.physical.contacts,'native_rewrites':w.native_rewrites,
                'mixed_rewrites':w.mixed_rewrites,'active_pairs':len(w.physical.u.active_pairs()),
                'output_present':w.out[0] in w.physical.u.agents,'agents':len(w.physical.u.agents),
                'assay':w.assay(),'state_hash':digest(self.state())}


def trial(damage:int,seed:int,*,flow=True,contact=True,frontload=False,
          reserve=24,starting=8,epochs=60,interval=3,damage_at=(20,40),record=False):
    w=FluxWorld.start(damage,seed,reserve=reserve,starting=starting,flow=flow,
                      contact=contact,interval=interval,frontload=frontload,damage_at=damage_at)
    initial=w.state(); events=[]; checks=[]; active_epochs=0
    check_at={0,10,19,20,30,39,40,50,epochs}
    def snap():
        s=w.stats()
        return {'epoch':w.world.cycles,'function':s['assay']==REFERENCE,'assay':s['assay'],
                'active':s['active_pairs']>0,'mixed_rewrites':s['mixed_rewrites'],
                'native_rewrites':s['native_rewrites'],'contacts':s['contacts'],
                'reserve':s['reserve_remaining'],'nodes':s['agents']}
    checks.append(snap())
    for _ in range(epochs):
        ev=w.advance();active_epochs+=bool(ev['physics'].get('rewrites'))
        if record:events.append(ev)
        if w.world.cycles in check_at:checks.append(snap())
    injuries=w.removals
    # Actual recovery after a *demonstrated* loss rather than post-hoc matching.
    repaired=[]
    for inj in injuries:
        future=[x for x in checks if x['epoch']>inj['epoch']]
        repaired.append(bool(inj['lost_function'] and future and any(x['function'] for x in future)))
    result={'damage':damage,'seed':seed,'flow':flow,'contact':contact,
            'frontload':frontload,'reserve':reserve,'starting':starting,'epochs':epochs,
            'interval':interval,'damage_at':list(damage_at),'active_epochs':active_epochs,
            'checkpoints':checks,'injuries':injuries,'repaired_after_loss':repaired,
            'both_recoveries':len(repaired)==2 and all(repaired),
            'functional_at_end':checks[-1]['function'],'active_at_end':checks[-1]['active'],
            'metrics':w.stats()}
    if record:result.update(initial_state=initial,events=events,final_state=w.state())
    return result


def screen(start=0,seeds=32,damages=(1,3,4,5),reserve=24,epochs=60):
    rows=[]
    for damage in damages:
        for seed in range(start,start+seeds):
            opts={'reserve':reserve,'epochs':epochs}
            feed=trial(damage,seed,**opts)
            closed=trial(damage,seed,flow=False,**opts)
            blocked=trial(damage,seed,contact=False,**opts)
            front=trial(damage,seed,frontload=True,**opts)
            rows.append({'damage':damage,'seed':seed,
                         'flow_active_epochs':feed['active_epochs'],
                         'closed_active_epochs':closed['active_epochs'],
                         'blocked_active_epochs':blocked['active_epochs'],
                         'frontload_active_epochs':front['active_epochs'],
                         'flow_release':feed['metrics']['reservoir_released'],
                         'flow_native_rewrites':feed['metrics']['native_rewrites'],
                         'closed_native_rewrites':closed['metrics']['native_rewrites'],
                         'flow_mixed_rewrites':feed['metrics']['mixed_rewrites'],
                         'closed_mixed_rewrites':closed['metrics']['mixed_rewrites'],
                         'flow_function_at_end':feed['functional_at_end'],
                         'closed_function_at_end':closed['functional_at_end'],
                         'flow_both_recoveries':feed['both_recoveries'],
                         'flow_repair_count':sum(feed['repaired_after_loss']),
                         'closed_repair_count':sum(closed['repaired_after_loss']),
                         'flow_demonstrated_loss_count':sum(x['lost_function'] for x in feed['injuries']),
                         'flow_active_at_end':feed['active_at_end'],
                         'closed_active_at_end':closed['active_at_end']})
    sums=lambda field:sum(r[field] for r in rows)
    s={'world_conditions':len(rows),'arms':4*len(rows),
       'flow_released_total':sums('flow_release'),
       'flow_more_rewrites':sum(r['flow_native_rewrites']>r['closed_native_rewrites'] for r in rows),
       'flow_more_active_epochs':sum(r['flow_active_epochs']>r['closed_active_epochs'] for r in rows),
       'flow_functional_at_end':sums('flow_function_at_end'),
       'no_flow_functional_at_end':sums('closed_function_at_end'),
       'flow_active_at_end':sums('flow_active_at_end'),
       'no_flow_active_at_end':sums('closed_active_at_end'),
       'function_losses_observed':sums('flow_demonstrated_loss_count'),
       'function_recoveries_after_loss':sums('flow_repair_count'),
       'two_recoveries_in_same_world':sums('flow_both_recoveries'),
       'sum_native_rewrites_flow':sums('flow_native_rewrites'),
       'sum_native_rewrites_no_flow':sums('closed_native_rewrites'),
       'sum_active_epochs_no_contact':sums('blocked_active_epochs'),
       'sum_active_epochs_frontloaded':sums('frontload_active_epochs')}
    return {'params':{'start':start,'seeds':seeds,'damages':list(damages),
                      'reserve':reserve,'epochs':epochs},'summary':s,'rows':rows}


def save(path,ob):
    Path(path).write_text(json.dumps(ob,sort_keys=True,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def verify_witness(record):
    p=record
    w=FluxWorld.restore(p['initial_state'])
    for logged in p['events']:
        ev=w.advance()
        if ev!=logged:raise AssertionError('Event replay mismatch')
    if w.state()!=p['final_state'] or w.stats()!=p['metrics']:
        raise AssertionError('Final witness state mismatch')
    return {'verified':True,'events':len(p['events']),'final_hash':digest(w.state()),
            'released':w.births,'function':w.stats()['assay']==REFERENCE}


def make_evidence():
    exploration=screen(0,16,epochs=48)
    holdout=screen(64,16,epochs=48)
    save('g013_exploration.json',exploration)
    save('g013_holdout.json',holdout)
    w=trial(5,11,epochs=48,record=True)
    save('g013_witness.json',w)
    print('EXPLORATION',canonical(exploration['summary']))
    print('HOLDOUT',canonical(holdout['summary']))
    print('WITNESS',canonical(verify_witness(w)))


def verify_evidence():
    results={}
    for name in ('exploration','holdout'):
        ob=json.loads(Path('g013_'+name+'.json').read_text())
        param=ob['params'];got=screen(param['start'],param['seeds'],tuple(param['damages']),param['reserve'],param['epochs'])
        if ob!=got:raise AssertionError('Evidence mismatch: '+name)
        results[name]=got['summary']
    w=json.loads(Path('g013_witness.json').read_text())
    results['witness']=verify_witness(w)
    return results

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=('experiment','verify'))
    args=p.parse_args()
    if args.action=='experiment':make_evidence()
    else: print('VERIFIED',canonical(verify_evidence()))
