"""Native-only receiver-port absorption property for Genesis interaction combinators.

The fixed receiver must survive. External attachments, deletions and environmental
contact are NOT part of this statement. A new native rewrite only acts on an
active principal-principal edge.
"""
from __future__ import annotations
import argparse,json,random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, ARITY
from genesis_explorer import random_net
from g016_port import token


def port_class(u,n,p):
    t=token(u,(n,p))
    if t['status']=='free':return 'free'
    if t['status']=='lost':return 'lost'
    return 'absorbing_principal' if t['peer_port']==0 else 'mutable_auxiliary'


def check_one(before,after):
    checks=0
    for n,typ in before.agents.items():
        if n not in after.agents:continue
        for p in range(1,ARITY[typ]+1):
            original=port_class(before,n,p)
            later=port_class(after,n,p)
            if original in ('free','absorbing_principal'):
                checks+=1
                if token(before,(n,p))!=token(after,(n,p)):
                    raise AssertionError(('absorbing_receiver_port_changed',n,p,original))
            if original!='mutable_auxiliary' and later=='mutable_auxiliary':
                raise AssertionError(('reopened_receiver_port',n,p,original,later))
    return checks


def sample(*,worlds=512,seed=800000):
    total=0;locked_checks=0;rules=Counter();agent_survivals=0
    for index in range(worlds):
        u=random_net(seed+index,n_agents=12,capacity=256,fuel=150,open_probability=.2)
        rng=random.Random(seed+index)
        for i in range(30):
            pairs=u.active_pairs()
            if not pairs:break
            pair=rng.choice(pairs)
            prev=Universe.from_state(u.state())
            rule=u.rewrite(*pair)
            rules[rule]+=1;total+=1
            locked_checks+=check_one(prev,u)
            agent_survivals+=len(prev.agents.keys() & u.agents.keys())
    return {'worlds':worlds,'native_rewrites':total,'receiver_port_absorption_checks':locked_checks,
            'surviving_agent_observations':agent_survivals,'rules':dict(rules),'violations':0}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--worlds',type=int,default=512);ap.add_argument('--output',default='g019_invariant_results.json');args=ap.parse_args()
    result=sample(worlds=args.worlds)
    Path(args.output).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(result)
