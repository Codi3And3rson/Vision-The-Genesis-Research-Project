"""Replay copy and reverse supply certificates; optionally regenerate all trials."""
import json,sys
from collections import Counter
from genesis_kernel import Universe,ARITY
from g064_recurrence import rooted,canon
import g179_copy as copying
import g179_supply as supply
from g165_research import ledger_trace, RULES

def load(name):
    with open(name) as f:return json.load(f)
def norm(x):return json.loads(json.dumps(x))
def demo(full=False):
    a=load('g179_copy.json');b=load('g179_supply.json');stats=Counter()
    for r in a['certificates']:
        u=Universe.from_state(r['initial']);rules=Counter()
        for p in r['trace']:rules[u.rewrite(*p)]+=1;stats['copy_replay_steps']+=1
        assert u.state()==r['final'] and rules==r['rules'] and not u.active_pairs()
        free=[p for n,s in u.agents.items() for p in [(n,i) for i in range(ARITY[s]+1)] if p not in u.wires];seen=set()
        for n,i in free:
            code,order=rooted(u,n);assert i==0 and norm(code)==r['payload_code'] and not seen.intersection(order);seen.update(order)
        assert len(free)==r['copies'] and seen==set(u.agents) and not set(dict(r['initial']['agents']))&seen
        stats['copy_certificates']+=1;stats['replayed_copies']+=len(free)
    r=a['negative'];u=Universe.from_state(r['initial']);assert u.rewrite(*r['trace'][0])=='delta-delta' and u.state()==r['final'];stats['negative_controls']+=1
    for k,r in b['control']['witnesses'].items():
        u,q,d=ledger_trace(Universe.from_state(r['predecessor']),r['trace']);assert q==(1,1,1) and d==int(k) and u.state()==r['final'] and canon(u)==canon(Universe.from_state(b['control']['root']));stats['two_ann_certificates']+=1;stats['reverse_plan_replay_steps']+=len(r['trace'])
    inherited=load('g178_results.json')['rows']
    for r,t in zip(b['rows'],inherited):
        assert r['label']==t['label'];w=r['witness']
        if w is None:assert r['max_mixed_run']==0;continue
        u,q,k=ledger_trace(Universe.from_state(w['predecessor']),w['trace']);assert q[0]==w['mixed'] and q[RULES.index(w['species'])]==1 and sum(q)==w['mixed']+1 and k==w['k']<=t['K'] and u.state()==w['final'] and canon(u)==canon(Universe.from_state(t['target']));stats['target_plan_certificates']+=1;stats['reverse_plan_replay_steps']+=len(w['trace'])
    if full:
        assert norm(copying.run())==a;assert norm(supply.run())==b
    return dict(stats=dict(stats),all_experiments_regenerated=full,exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo('--full' in sys.argv),indent=2))
