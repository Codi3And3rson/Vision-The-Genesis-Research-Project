"""Independent replay and frozen present-only holdout; no future reference used in admission."""
import json,random,itertools
from collections import Counter
from g144_conditional import *

def replay(r):
    u=clone(r['root']);ref=clone(r['initial_projection']);pend={tuple(q) for q in r['taps']+r['relay_pairs']};gm=module(r['guard']) if r['guard'] else None
    assert same(native_completion(u,pend,gm),ref);stats=Counter()
    for p in r['trace']:
        q=tuple(p);live=gm['live'] if gm else set();n=u.next_id;assert q in u.active_pairs();rule=u.rewrite(*q)
        if q in pend:pend.remove(q);assert rule=='delta-delta'
        elif set(q)<=live:gm['live'].difference_update(q);gm['live'].update(range(n,u.next_id))
        else:ref.next_id=n;assert ref.rewrite(*q)==rule
        assert same(native_completion(u,pend,gm),ref);assert len(u.agents)<=r['bound'];stats['native_replay_checks']+=1
    assert not pend and (not gm or not gm['live']) and same(u,clone(r['output']));return stats

def holdout():
    data=json.load(open('g144_branches.json'));cores=json.load(open('g136_cores.json'))['rows'];rng=random.Random(144887);rows=[];survey=[];negative=0
    for c in cores:
        u=clone(c['min_state']);counts=Counter();n=0
        for j in range(24):
            for _ in range(rng.randrange(19,68)):u.rewrite(*rng.choice(u.active_pairs()))
            cand=present(u);all_delta=sorted(a for a,s in u.agents.items() if s=='delta');bad=next((q for q in itertools.combinations(all_delta,4) if q not in cand),None)
            if bad:
                state=u.state()
                try:install(u,bad,data,'latent_delta')
                except AssertionError:negative+=1;n+=1
                else:raise AssertionError('nonclosed quartet admitted')
                assert u.state()==state
            if not cand:counts['abstain']+=1;continue
            # Fixed rule: lexicographically first closed quartet, increasing current IDs; no branch targeting.
            q=min(cand);r=run_trial(u,q,c,data,'latent_gamma',rng.randrange(2**32),delay=12,steps=80);r['holdout_index']=j;rows.append(r);counts[str(r['branch'])]+=1
        survey.append(dict(parent=c['id'],frontiers=24,counts=dict(counts),rejections=n));print('holdout',c['id'],dict(counts),flush=True)
    return dict(survey=survey,rows=rows,negative_rejections=negative)

def main():
    z=json.load(open('g144_conditional.json'));s=Counter()
    for r in z['rows']:s.update(replay(r))
    print('independent replay',dict(s),flush=True);h=holdout();hs=Counter()
    for r in h['rows']:hs.update(r['stats'])
    h['stats']=dict(hs);json.dump(dict(independent=dict(s),holdout=h),open('g144_verify.json','w'),indent=2);print('TOTAL holdout',len(h['rows']),h['negative_rejections'],dict(hs),flush=True)
if __name__=='__main__':main()
