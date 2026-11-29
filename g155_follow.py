"""Post-fission continuation: exact ancestor returns and certified core membership.
Search only; unrecognized active graphs remain unclassified unless a certificate is found.
"""
import json,collections,random
from pathlib import Path
from g143_guard import clone,components
from g064_recurrence import canon,mapping
from g151_turnover import sub
from g095_cycle_growth import directed_cycle

def load(n):return json.loads(Path(n).read_text())
def signature(u):return tuple(sorted(collections.Counter(u.agents.values()).items())),len(u.wires)
def catalogue():
    rng=random.Random(155040);cat=collections.defaultdict(dict);counts={}
    for r in load('g136_cores.json')['rows']:
        u=clone(r['min_state']);u.capacity=8192;u.fuel=1000000
        for i in range(256):
            cat[signature(u)].setdefault(canon(u),[]).append((r['id'],u.state()));ps=u.active_pairs();assert ps;u.rewrite(*rng.choice(ps))
        counts[r['id']]=256
    return cat,counts

def classify(u,cat):
    k=signature(u)
    if k in cat:
        c=canon(u)
        if c in cat[k]:
            id,s=cat[k][c][0];m=mapping(u,clone(s));assert m;return dict(kind='certified_core',id=id,target=s,mapping=m)
    if not u.active_pairs():return dict(kind='inactive')
    cy=directed_cycle(u)
    if cy:return dict(kind='mixed_cycle',cycle=cy)
    return None

def run():
    data=load('g155_search.json');cat,catcounts=catalogue();rng=random.Random(155041);rows=[];stats=collections.Counter()
    for idx,r in enumerate(data['witnesses']):
        if not r.get('split_only'):continue
        root=clone(r['root']);u=clone(root);history=collections.defaultdict(list)
        for j,q in enumerate(r['trace']):
            if len(u.agents)<=64:history[signature(u)].append((j,u.state()))
            u.rewrite(*q)
        assert u.state()==r['final'];cs=components(u);assert len(cs)>1;children=[]
        for g in cs:
            v=sub(u,g);s0=v.state();p=[];outcome=None;returns=[]
            for i in range(129):
                if signature(v) in history and len(components(v))==1 and v.active_pairs():
                    for j,s in history[signature(v)]:
                        stats['return_comparisons']+=1;m=mapping(clone(s),v)
                        if m:returns.append(dict(ancestor_step=j,mapping=m,continuation=p.copy(),final=v.state(),ancestor=s));break
                if outcome is None:
                    c=classify(v,cat)
                    if c:outcome=dict(**c,step=i,state=v.state(),trace=p.copy())
                if not v.active_pairs() or len(v.agents)>128 or i==128 or len(components(v))!=1:break
                # Continue even after classifying if bounded; don't stop at a growth certificate.
                q=rng.choice(v.active_pairs());v.rewrite(*q);p.append(q);stats['steps']+=1
            if outcome is None:outcome=dict(kind='unresolved',step=len(p),state=v.state(),trace=p)
            stats[outcome['kind']]+=1;stats['returns']+=len(returns);children.append(dict(initial=s0,classification=outcome,returns=returns,continuation=p,final=v.state()))
        if sum(x['classification']['kind']=='certified_core' for x in children)>=2:stats['two_certified_children']+=1
        rows.append(dict(search_index=idx,children=children));stats['splits']+=1
    return dict(stats=dict(stats),catalogue_frontiers=catcounts,rows=rows)
if __name__=='__main__':
    z=run();Path('g155_follow.json').write_text(json.dumps(z,indent=2)+'\n');print(z['stats'],flush=True)
