"""G-034 scoped auxiliary-leaf invariance experiment and replay.

Theorem tested: severing a surviving agent's AUXILIARY-port wire cannot
suppress other native active-pair rewrites or prevent an already-free distinct
principal from being free. Original six genesis_kernel.Universe rules unchanged.

Host actions are explicitly labeled; a principal-port cut is a negative control.
"""
from __future__ import annotations
import json
import random
from collections import Counter
from genesis_kernel import Universe,digest,ARITY
from g030_coupling import sever


def make_random_world(seed,variant='free'):
    rng=random.Random(seed)
    u=Universe(capacity=1200,fuel=70)
    n=rng.randint(4,12)
    ids=[u.new_agent('gamma' if j==0 else rng.choice(('gamma','delta','epsilon')))
         for j in range(n)]
    r=ids[0]; obs=(r,2)
    available=[(node,p) for node in ids for p in range(ARITY[u.agents[node]]+1)
               if (node,p) not in (obs,(r,0))]
    q=rng.choice(available)
    u.connect(obs,q)
    available.remove(q)
    if variant=='aux-linked':
        eligible=[port for port in available if port[1]>0]
        if eligible:
            rp=rng.choice(eligible);u.connect((r,0),rp);available.remove(rp)
    elif variant!='free':
        raise ValueError('Unknown receiver principal configuration')
    # Deliberately ensure principal-active computation in many random worlds.
    ps=[p for p in available if p[1]==0 and p[0]!=r]
    if len(ps)>1 and rng.random()<.85:
        x,y=rng.sample(ps,2);u.connect(x,y)
        available.remove(x);available.remove(y)
    rng.shuffle(available)
    # Occasional unconnected ports are deliberately allowed.
    while len(available)>1:
        x=available.pop()
        if rng.random()<.33:continue
        y=available.pop()
        u.connect(x,y)
    u.validate()
    assert not any(r in pair for pair in u.active_pairs())
    assert u.wires.get(obs) is not None
    return u,obs


def leaf_equivalent(u,v,obs):
    """States differ by at most one passive observer-auxiliary edge."""
    if u.agents!=v.agents or u.next_id!=v.next_id or u.fuel!=v.fuel or u.tick!=v.tick:
        return False
    if (obs[0] not in u.agents or obs[1]==0):return False
    peer=u.wires.get(obs)
    if peer is None:
        return u.wires==v.wires
    if obs in v.wires or peer in v.wires:return False
    rest={p:q for p,q in u.wires.items() if p!=obs and p!=peer}
    return rest==v.wires


def trial(seed,horizon=18,trace=False,variant='free'):
    full,obs=make_random_world(seed,variant=variant)
    initial=full.state();cut=Universe.from_state(initial)
    peer=sever(cut,obs)
    assert peer is not None
    assert leaf_equivalent(full,cut,obs)
    native=0;rules=Counter();events=[];interrupted=False;receiver_censored=False
    for step in range(horizon+1):
        assert leaf_equivalent(full,cut,obs),f'Leaf invariant failed seed={seed} step={step}'
        assert full.active_pairs()==cut.active_pairs(),f'Active pair mismatch seed={seed}'
        # When a principal is free in the uncut world, it must also be free
        # in the leaf-cut world. Distinct gate agents are all covered.
        for a in full.agents:
            if a!=obs[0] and (a,0) not in full.wires:
                assert (a,0) not in cut.wires,f'Blocked released principal seed={seed}'
        pairs=full.active_pairs()
        if not pairs:break
        if any(obs[0] in pair for pair in pairs):
            receiver_censored=True;break
        if step==horizon:interrupted=True;break
        pair=pairs[0]
        x=full.rewrite(*pair);y=cut.rewrite(*pair)
        assert x==y
        rules[x]+=1;native+=1
        if trace:
            events.append({'pair':list(pair),'rule':x,'full_hash':digest(full.state()),
                           'cut_hash':digest(cut.state())})
    return {'seed':seed,'variant':variant,'receiver_activation_censored':receiver_censored,'initial_state':initial if trace else None,
            'observed_port':list(obs),'severed_peer':list(peer),
            'native_rewrites':native,'rules':dict(rules),
            'horizon_limited':interrupted,'both_quiescent':not full.active_pairs(),
            'final_uncut_hash':digest(full.state()),'final_cut_hash':digest(cut.state()),
            **({'events':events,'final_uncut':full.state(), 'final_cut':cut.state()} if trace else {})}


def survey(seed=340340,attempts=4000,horizon=18,archive=8):
    stats=Counter();rules=Counter();histories=[]
    for i in range(attempts):
        variant='free' if i%2==0 else 'aux-linked'
        x=trial(seed+i,horizon,trace=i<archive,variant=variant)
        stats['trials_passed']+=1
        stats['variant_'+variant]+=1
        stats['receiver_activation_censored']+=int(x['receiver_activation_censored'])
        stats['native_rewrites']+=x['native_rewrites']
        stats['quiescent_within_horizon']+=int(x['both_quiescent'])
        stats['horizon_limited']+=int(x['horizon_limited'])
        for name,n in x['rules'].items():rules[name]+=n
        if i<archive:histories.append(x)
    return {'seed':seed,'attempts':attempts,'horizon':horizon,'counts':dict(stats),
            'native_rules':dict(rules),'histories':histories,
            'scope':'Random port graphs with gamma receiver and observed auxiliary port 2; receiver principal free or initially linked to an auxiliary. Stop before any rewrite that would consume receiver. Same native rewrite pair sequence in cut/uncut worlds; no claim about consumed receiver or cuts to principal ports.'}


def replay_one(x):
    a=Universe.from_state(x['initial_state']);b=Universe.from_state(x['initial_state'])
    peer=sever(b,tuple(x['observed_port']))
    assert list(peer)==x['severed_peer']
    assert leaf_equivalent(a,b,tuple(x['observed_port']))
    for ev in x['events']:
        pair=tuple(ev['pair']);assert a.active_pairs()==b.active_pairs()
        assert a.rewrite(*pair)==ev['rule']
        assert b.rewrite(*pair)==ev['rule']
        assert digest(a.state())==ev['full_hash']
        assert digest(b.state())==ev['cut_hash']
        assert leaf_equivalent(a,b,tuple(x['observed_port']))
    assert a.state()==x['final_uncut'] and b.state()==x['final_cut']
    assert digest(a.state())==x['final_uncut_hash']
    assert digest(b.state())==x['final_cut_hash']
    return len(x['events'])


def principal_port_negative_control():
    u=Universe(capacity=8,fuel=20)
    a=u.new_agent('gamma');b=u.new_agent('delta')
    u.connect((a,0),(b,0))
    before=u.active_pairs()
    v=Universe.from_state(u.state());sever(v,(a,0))
    after=v.active_pairs()
    assert before and not after
    return {'original_active_pairs':[list(p) for p in before],
            'after_principal_cut_active_pairs':[list(p) for p in after],
            'reason':'The invariant applies to an auxiliary leaf, not to a principal active-pair edge.'}

if __name__=='__main__':
    print(json.dumps(survey(),indent=2))
