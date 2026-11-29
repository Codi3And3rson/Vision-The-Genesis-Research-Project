"""G-042: open-loop logical addressing of G-041's native-born gate bank.

The INPUT TARGET is computed entirely from a public-symbol-history shadow queue,
never by searching or reading the Universe graph. It is NOT endogenous routing:
external host code supplies packets, calculates the target agent ID, and contacts
that physical agent. The root is not a physical input dock. A gamma input adds
bank capacity; delta consumes it. Native births and allocation offsets are
checked independently against actual kernel events in the experimental verifier.
"""
from __future__ import annotations
import argparse
import itertools
import json
from collections import deque, Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable
from genesis_kernel import Universe, digest
from g040_cascade import SYMS, external_packet
from g041_gate_bank import seed, native_drain, bank
from g016_port import token

ROOT=Path(__file__).resolve().parent
KERNEL_SHA='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def symbol_word(word):
    if isinstance(word,str):
        if all(c in 'GD' for c in word):return tuple({'G':'gamma','D':'delta'}[c] for c in word)
        raise ValueError('String words must use G/D')
    values=tuple(word)
    if any(v not in SYMS for v in values):raise ValueError('Unknown symbol')
    return values

@dataclass
class ShadowAddressPlan:
    """No Universe parameter or graph reads. Inputs: chronological G/D symbols.

    The arithmetic is an empirical property of this specific 5-agent seed,
    3-agent packet, deterministic native creation order and 6-rule kernel,
    NOT an invariant of arbitrary interaction nets. The plan may fail if the
    packet/kernel/ID allocation semantics change.
    """
    cursor:int=6
    completed:int=0
    queue:deque[int]=field(default_factory=deque)

    def next(self,symbol):
        if symbol not in SYMS:raise ValueError(symbol)
        stage=self.completed+1
        if stage!=1 and not self.queue:return None
        gate=1 if stage==1 else self.queue.popleft()
        packet_ids=list(range(self.cursor,self.cursor+3))
        birth_start=self.cursor+3
        if stage==1:
            births=4 if symbol=='gamma' else 8
            additions=[birth_start,birth_start+1] if symbol=='gamma' else [birth_start+5]
        else:
            births=8 if symbol=='gamma' else 0
            additions=[birth_start+4,birth_start+5] if symbol=='gamma' else []
        self.queue.extend(additions)
        self.cursor=birth_start+births
        self.completed=stage
        return {'stage':stage,'symbol':symbol,'gate_id':gate,
                'packet_ids':packet_ids,'native_allocations':list(range(birth_start,self.cursor)),
                'native_gates_added':additions,'queue_after':list(self.queue),
                'predicted_next_id':self.cursor,
                'host_still_chooses_target_id':True,'graph_inspection_used_for_routing':False}


def run(word,*,trace=False,scheduler='min',scheduler_seed=0,check_after=False,
        capacity=4096,fuel=4096):
    word=symbol_word(word)
    if not word:raise ValueError('Empty word')
    u,r=seed(capacity=capacity,fuel=fuel)
    initial=u.state() if trace else None
    planner=ShadowAddressPlan()
    stages=[]
    born=set()
    for symbol in word:
        plan=planner.next(symbol) # <-- NO state read, graph walk, or bank scan
        if plan is None:break
        if trace:before=u.state()
        before_obs=token(u,(r['root'],1))
        ids=external_packet(u,plan['gate_id'],symbol)
        if ids!=plan['packet_ids']:
            raise AssertionError('Expected packet ID allocation failed')
        if trace:contacted=u.state()
        rewrites,events=native_drain(u,scheduler=scheduler,
            seed_value=scheduler_seed+plan['stage']*100003,trace=trace,horizon=200)
        if rewrites<1:raise AssertionError('Contact did not trigger native computation')
        if not u.agents.get(r['root'])=='delta' or u.active_pairs():
            raise AssertionError('Root destroyed or not quiescent')
        if u.next_id!=plan['predicted_next_id']:
            raise AssertionError('Predicted native allocation count differs')
        born.update(plan['native_allocations'])
        panel={**plan,'native_rewrites':rewrites,'native_final_hash':digest(u.state()),
               'root_before':before_obs,'root_after':token(u,(r['root'],1)),
               'all_quiescent':True}
        if check_after:
            # Audit reads the graph AFTER this contact; it never feeds the controller.
            observed=bank(u,r['root'],born)
            panel['audit_bank_matches']=observed==list(planner.queue)
            if observed!=list(planner.queue):
                raise AssertionError(('Open-loop queue diverged from actual net',observed,list(planner.queue)))
        if trace:
            panel.update({'before_state':before,'contacted_state':contacted,
                          'native_events':events,'native_final_state':u.state()})
        stages.append(panel)
    return {'experiment':'G-042','word':''.join('G' if t=='gamma' else 'D' for t in word),
            'accepted':len(stages),'complete':len(stages)==len(word),
            'stalled_before':len(stages)+1 if len(stages)<len(word) else None,
            'gate_available_after':bool(planner.queue),
            'predicted_queue_after':list(planner.queue),
            'root_observation':token(u,(r['root'],1)),
            'native_rewrites':sum(x['native_rewrites'] for x in stages),
            'live_agents':len(u.agents),'final_hash':digest(u.state()),
            'graph_inspection_for_routing':False,
            'host_packet_creation_and_target_contact':True,
            'all_contacted_post_first_native_born':all(s['stage']==1 or s['gate_id'] in
                set(itertools.chain.from_iterable(x['native_allocations'] for x in stages[:i]))
                for i,s in enumerate(stages)),
            'stages':stages,
            **({'initial_state':initial,'final_state':u.state()} if trace else {})}


def binary_survey(depth=8):
    rows={}
    for n in range(1,depth+1):
        outcomes=Counter();distinct_readouts=set()
        for w in itertools.product(SYMS,repeat=n):
            outcome=run(w,check_after=True)
            outcomes['attempted']+=1
            outcomes['completed']+=outcome['complete']
            outcomes['completed_and_next_available']+=outcome['complete'] and outcome['gate_available_after']
            outcomes['stalled']+=not outcome['complete']
            if outcome['complete']:distinct_readouts.add(json.dumps(outcome['root_observation'],sort_keys=True))
        rows[str(n)]={**dict(outcomes),'distinct_fixed_root_readouts':len(distinct_readouts)}
    return {'depths':rows,'method':'open-loop shadow FIFO queue, independently posthoc audited, not graph-selected'}


def schedule_survey(depth=6):
    from g041_gate_bank import run as baseline
    counts=Counter();different=[]
    for n in range(1,depth+1):
      for bits in itertools.product(SYMS,repeat=n):
        baseline_case=baseline(bits)
        for schedule,seed_value in (('min',0),('max',0),('random',3),('random',11)):
            got=run(bits,scheduler=schedule,scheduler_seed=seed_value,check_after=True)
            counts['checks']+=1
            if got['complete']!=baseline_case['complete']:different.append((bits,schedule))
            if got['complete']:counts['completed']+=1
            if schedule=='min' and got['final_hash']!=baseline_case['final_hash']:
                raise AssertionError('Native graph mismatch with G-041 baseline')
    return {'depth':depth,'counts':dict(counts),'different_completion':different,
            'posthoc_graph_lookups_are_audits_not_routing':True}



def relabeling_control():
    """Counterexample: host-side predicted numeric IDs are not intrinsic addresses."""
    from g036_selector import relabel
    original,roles=seed()
    alternate,new_roles=relabel(original,roles,0)
    guessed=ShadowAddressPlan().next('gamma')['gate_id']
    return {'relabel_seed':0,'original_initial_gate':roles['initial_gate'],
            'relabelled_actual_initial_gate':new_roles['initial_gate'],
            'shadow_hardcoded_initial_gate':guessed,
            'shadow_address_matches_relabelled_target':guessed==new_roles['initial_gate'],
            'graph_identical_up_to_agent_ids':len(alternate.agents)==len(original.agents),
            'addressing_depends_on_known_seed_labels':True}

def study():
    trace=run('GGDGGDDG',trace=True,check_after=True)
    unary_trace=run('G'*40,trace=True,check_after=True)
    sequence=run('G'*100,check_after=True)
    compare=binary_survey(8)
    robust=schedule_survey(5)
    assert compare['depths']['8']['completed']==110
    return {'kernel_sha256':KERNEL_SHA,'experiment':'G-042',
            'finding':'public-history address prediction without graph search; still host-selected gate IDs',
            'native_trace':trace,'unary_40_trace':unary_trace,'unary_100_summary':{k:v for k,v in sequence.items() if k!='stages'},
            'unary_100_final_stage':sequence['stages'][-1],
            'binary_survey':compare,'scheduler_survey':robust,'relabeling_control':relabeling_control(),
            'fixed_physical_dock_demonstrated':False,
            'native_router_demonstrated':False,
            'full_history_native_readout_demonstrated':False}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--output',default='g042_address_results.json');args=a.parse_args()
    out=study();(ROOT/args.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'unary_100_complete':out['unary_100_summary']['complete'],
                      'depth_8':out['binary_survey']['depths']['8'],
                      'scheduler_checks':out['scheduler_survey']['counts']['checks'],
                      'trace_rewrites':out['native_trace']['native_rewrites']},indent=2))
