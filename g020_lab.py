"""G-020: nonabsorbing fixed-receiver communication, original six rules intact.

External inputs are single isolated delta/gamma/epsilon agents. Observation is
passive. The receiver is never replaced or reattached. This is an experimental
search, not an autonomous inhabitant or a programmable repair mechanism.
"""
from __future__ import annotations
import argparse, json, random
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe, digest
from g018_search import initial, observed
from g019_lab import unique_nearest, mutate, relabel_checks
from g019_invariants import port_class

TERMINAL = ('free', 'absorbing_principal')


def receive(u: Universe, receiver: int, sequence='d'*8, scheduler='min', random_seed=0,
            keep_trace=False, steps_per_pulse=100):
    """Same world, same receiver, graph-only deterministic source policy.

    A response requires native-rewrite change after attachment; no reset. Each
    round's output state and port absorption class are recorded separately.
    """
    w=Universe.from_state(u.state())
    rng=random.Random(random_seed)
    records=[]; events=[]; states=[]; initial_state=w.state()
    for number, symbol in enumerate(sequence,1):
        if receiver not in w.agents:
            records.append({'round':number,'stop':'receiver_lost','qualified':False});break
        if w.active_pairs():
            records.append({'round':number,'stop':'active_before_input','qualified':False});break
        source,problem=unique_nearest(w,(receiver,1))
        if problem:
            records.append({'round':number,'stop':problem,'qualified':False});break
        before=observed(w,(receiver,1),'dual')
        if keep_trace:states.append(w.state())
        new=w.new_agent({'d':'delta','g':'gamma','e':'epsilon'}[symbol])
        w.connect((source[0],0),(new,0))
        attachment=observed(w,(receiver,1),'dual')
        if keep_trace: events.append({'round':number,'type':'external_input','symbol':symbol,'source':source[0],'node':new,'hash':digest(w.state())})
        native=0; changed=0; nonabsorbing_changes=0;rules=Counter()
        for _ in range(steps_per_pulse):
            pairs=w.active_pairs()
            if not pairs:break
            a,b=pairs[0] if scheduler=='min' else pairs[-1] if scheduler=='max' else rng.choice(pairs)
            previous=observed(w,(receiver,1),'dual')
            old_class={p:port_class(w,receiver,p) for p in (1,2)} if receiver in w.agents else {}
            rule=w.rewrite(a,b)
            native+=1;rules[rule]+=1
            after_step=observed(w,(receiver,1),'dual')
            if previous!=after_step:
                changed+=1
                for p in (1,2):
                    key=f'port{p}'
                    if previous[key]!=after_step[key] and receiver in w.agents and old_class[p]=='mutable_auxiliary' and port_class(w,receiver,p)=='mutable_auxiliary':
                        # Validity of this implication is tested independently.
                        assert rule in ('gamma-gamma','delta-delta'),(rule,p)
                        nonabsorbing_changes+=1
            if keep_trace:events.append({'round':number,'type':'native_rewrite','pair':[a,b],'rule':rule,'hash':digest(w.state())})
        after=observed(w,(receiver,1),'dual')
        stop='quiescent' if not w.active_pairs() else 'step_limit'
        surviving=receiver in w.agents
        classes={f'port{p}':port_class(w,receiver,p) if surviving else 'lost' for p in (1,2)}
        qualified=(surviving and before!=after and attachment==before and changed>0 and stop=='quiescent')
        records.append({'round':number,'input':symbol,'qualified':qualified,'source_distance':source[1],
                        'before':before,'after_attachment':attachment,'after':after,
                        'native_rewrites':native,'native_output_changes':changed,
                        'nonabsorbing_changes':nonabsorbing_changes,
                        'mutable_ports':sum(x=='mutable_auxiliary' for x in classes.values()),
                        'port_classes':classes,'rules':dict(rules),'stop':stop,
                        'state_hash':digest(w.state())})
        if stop!='quiescent':break
    streak=0
    for record in records:
        if record.get('qualified'):streak+=1
        else:break
    out={'sequence':sequence,'receiver':receiver,'streak':streak,'rounds':records,
         'initial_hash':digest(initial_state),'final_hash':digest(w.state()),
         'total_nonabsorbing_changes':sum(r.get('nonabsorbing_changes',0) for r in records),
         'last_mutable':records[min(streak,len(records))-1].get('mutable_ports',0) if streak else 0}
    if keep_trace:out.update({'initial_state':initial_state,'final_state':w.state(),'events':events,'pre_round_states':states})
    return out


def screen(start=75000,n=1024,size=17):
    counts=Counter(); witnesses=[]; candidates=[]
    for idx in range(start,start+n):
        generated=initial(idx,size=size)
        if generated is None:
            counts['ineligible']+=1;continue
        u,a=generated
        r=receive(u,a[0])
        counts['eligible']+=1
        counts[f'streak_{min(r["streak"],7)}']+=1
        if r['streak']>=4:
            candidates.append({'index':idx,'streak':r['streak'],'mutable_after_streak':r['last_mutable']})
        if r['streak']>=3:
            witnesses.append({'index':idx,'anchor':list(a),'initial_state':u.state(),'result':r})
        for row in r['rounds'][:r['streak']]:
            counts[f'productive_round_mutable_{row["mutable_ports"]}']+=1
            if row['nonabsorbing_changes']:
                counts['rounds_with_native_nonabsorbing_change']+=1
    return {'parameters':{'start':start,'n':n,'size':size,'sequence':'d'*8,'source_policy':'G-019 geometric/structural'},
            'counts':dict(counts),'candidates':candidates,'witnesses':witnesses}


def search_mutations(index=37726,size=13,attempts=5000,seed=20261122):
    base,anchor=initial(index,size=size)
    rng=random.Random(seed);base_r=receive(base,anchor[0]);pool=[(base,base_r)]
    best=base_r['streak'];winning=base.state();count=Counter();best_found=[];evaluated=0
    # Fitness favors a usable receiver after repeated messages, not mere rewrites.
    def fitness(result):
        streak=result['streak']
        post=result['rounds'][:streak]
        return (streak, result['last_mutable'],sum(q['mutable_ports'] for q in post),result['total_nonabsorbing_changes'])
    for it in range(attempts):
        parent=pool[rng.randrange(len(pool))][0]
        candidate=mutate(parent,anchor,rng.getrandbits(60))
        if candidate is None:continue
        evaluated+=1
        result=receive(candidate,anchor[0])
        score=result['streak'];count[str(score)]+=1
        if score>best:
            best=score;winning=candidate.state();best_found.append({'iteration':it,'streak':best,'receiver_mutable':result['last_mutable']})
        if score>=max(2,best-2):
            pool.append((candidate,result))
            if len(pool)>48:
                pool.sort(key=lambda t:fitness(t[1]),reverse=True)
                pool=pool[:30]+rng.sample(pool[30:],8)
        if best>=7:break
    winner=Universe.from_state(winning)
    return {'parameters':{'index':index,'size':size,'attempts':attempts,'seed':seed},
            'evaluated':evaluated,'histogram':dict(count),'best_streak':best,
            'improvements':best_found,'winner_initial_state':winning,'winner':receive(winner,anchor[0],keep_trace=True)}


def nonabsorbing_step_audit(worlds=1024,seed=710020):
    """Audit every surviving auxiliary port after all native rules, not only winners."""
    from genesis_explorer import random_net
    rng=random.Random(seed);count=Counter();examples={};violations=[]
    for i in range(worlds):
        w=random_net(seed+i,n_agents=12,capacity=256,fuel=120,open_probability=.2)
        for _ in range(50):
            pairs=w.active_pairs()
            if not pairs:break
            prev=Universe.from_state(w.state());a,b=rng.choice(pairs)
            rule=w.rewrite(a,b);count['rewrites']+=1;count[f'rule_{rule}']+=1
            for rec in set(prev.agents)&set(w.agents):
                for p in (1,2):
                    if prev.agents[rec]=='epsilon':continue
                    key=(rec,p)
                    old_class=port_class(prev,rec,p);new_class=port_class(w,rec,p)
                    if old_class=='mutable_auxiliary' and new_class=='mutable_auxiliary':
                        count['still_mutable_ports']+=1
                        if observed(prev,(rec,1),'dual')[f'port{p}']!=observed(w,(rec,1),'dual')[f'port{p}']:
                            count['nonabsorbing_port_changes']+=1
                            count[f'nonabsorbing_changes_{rule}']+=1
                            if rule not in ('gamma-gamma','delta-delta'):
                                violations.append([i,a,b,rule,rec,p])
                    elif old_class=='mutable_auxiliary' and new_class in TERMINAL:
                        count['absorptions']+=1
                        count[f'absorptions_{rule}']+=1
                    elif old_class in TERMINAL and new_class=='mutable_auxiliary':
                        violations.append([i,a,b,'reopened',rec,p])
    return {'parameters':{'worlds':worlds,'seed':seed},'counts':dict(count),'violations':violations}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['screen','mutate','audit']);p.add_argument('--start',type=int,default=75000);p.add_argument('--n',type=int,default=1024);p.add_argument('--size',type=int,default=17);p.add_argument('--index',type=int,default=37726);p.add_argument('--attempts',type=int,default=5000);p.add_argument('--seed',type=int,default=20261122);p.add_argument('--out',required=True)
    a=p.parse_args()
    value=screen(a.start,a.n,a.size) if a.mode=='screen' else search_mutations(a.index,a.size,a.attempts,a.seed) if a.mode=='mutate' else nonabsorbing_step_audit(a.n,a.seed)
    Path(a.out).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
    print(a.out,value['counts'] if 'counts' in value else {'best':value['best_streak'],'evaluated':value['evaluated']})
