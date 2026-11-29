"""Native conversion, epsilon predecessors and parity-certified minimal cores.
Only actual native forward edges certify conversion. Search bounds are explicit.
"""
from g101_invariant import freeports, full_inverse, fresh, fork, edges, inverse_comm
from g064_recurrence import canon, rooted, matchings
from genesis_kernel import Universe, ARITY
from itertools import combinations, product
from collections import Counter, deque
import json, random

def inverse_epsilon(t, add_pair=True):
    es=edges(t); a,b=t.next_id,t.next_id+1
    eps=sorted(x for x,k in t.agents.items() if k=='epsilon')
    for x,y in combinations(eps,2):
        for k in ('gamma','delta'):
            for z,w in ((x,y),(y,x)):
                mp={(z,0):(a,1),(w,0):(a,2)}
                v=Universe(capacity=256,fuel=1000000,agents={i:k0 for i,k0 in t.agents.items() if i not in (x,y)},next_id=b+1)
                v.agents[a]=k;v.agents[b]='epsilon';v.connect((a,0),(b,0))
                for p,q in es:v.connect(mp.get(p,p),mp.get(q,q))
                yield v,(a,b),k+'-epsilon'
    if add_pair:
        v=fork(t);v.capacity=256;v.fuel=1000000
        a=v.new_agent('epsilon');b=v.new_agent('epsilon');v.connect((a,0),(b,0))
        yield v,(a,b),'epsilon-epsilon'

def epsilon_inverse(t):
    root=canon(t); seen={}; counts=Counter()
    for v,p,rule in inverse_epsilon(t):
        counts['labelled']+=1;w=fork(v)
        assert w.rewrite(*p)==rule and canon(w)==root
        assert freeports(v)==freeports(t)
        key=canon(v)
        if key not in seen:seen[key]=(v,p,rule);counts[rule]+=1
    return seen,dict(counts)

def convert_edges(u,allow_growth=False):
    # Native forward non-increasing edges and inverse commutations / erasures.
    # If enabled, forward commutations also allowed. No inverse annihilations.
    for p in u.active_pairs():
        if not allow_growth and {u.agents[x] for x in p}=={'gamma','delta'}:continue
        v=fork(u);r=v.rewrite(*p)
        yield v,dict(direction='forward',pair=p,rule=r)
    for v,p in inverse_comm(u):
        v.capacity=256;v.fuel=1000000;w=fork(v);r=w.rewrite(*p);assert canon(w)==canon(u)
        yield v,dict(direction='reverse',pair=p,rule=r)
    for v,p,r in inverse_epsilon(u,False):
        w=fork(v);assert w.rewrite(*p)==r and canon(w)==canon(u)
        yield v,dict(direction='reverse',pair=p,rule=r)

def minimize(s,extra=0,limit=500,stop_min=True,known_floor=None):
    t=fresh(s);root=canon(t);floor=known_floor if known_floor is not None else 2+len(t.agents)%2;bound=len(t.agents)+extra
    states={root:t.state()};parents={root:None};q=deque([root]);best=root;cnt=Counter();status='closed_subrelation'
    while q:
        key=q.popleft();u=fresh(states[key]);cnt['expanded']+=1
        if len(u.agents)<len(states[best]['agents']):best=key
        if stop_min and len(u.agents)==floor:status='parity_floor';best=key;break
        if cnt['expanded']>=limit:status='state_limit';break
        for v,e in convert_edges(u,extra>0):
            cnt['edges']+=1
            if len(v.agents)>bound:cnt['population_omitted']+=1;continue
            k=canon(v)
            if k in states:continue
            states[k]=v.state();parents[k]=(key,e);q.append(k)
    path=[];k=best
    while parents[k] is not None:
        prev,e=parents[k];path.append(dict(**e,state=states[k]));k=prev
    return dict(initial=t.state(),core=states[best],path=path[::-1],floor=floor,status=status,counts=dict(cnt),discovered=len(states),bound=bound,limit=limit)

def verify_path(r):
    u=fresh(r['initial']);c=Counter()
    for e in r['path']:
        v=fresh(e['state']);p=tuple(e['pair']);w=fork(u if e['direction']=='forward' else v)
        assert w.rewrite(*p)==e['rule'];assert canon(w)==canon(v if e['direction']=='forward' else u)
        assert len(u.agents)%2==len(v.agents)%2
        c[e['direction']+'_'+e['rule']]+=1;u=v
    assert canon(u)==canon(fresh(r['core']));return c

def sources():
    for i,r in enumerate(json.load(open('g095_cycle_growth.json'))):yield 'G095',i,r['initial']
    for i,r in enumerate(json.load(open('g097_recurrence_results.json'))['rows']):yield 'G097',i,r['entry']
    for i,r in enumerate(json.load(open('g101_long.json'))):yield 'G101',i,r['terminal']
    for i,r in enumerate(json.load(open('g102_hidden.json'))['rows']):yield 'G102_hidden',i,r['target']

def run():
    rows=[];cache={}
    for group,i,s in sources():
        k=canon(fresh(s))
        # Run separately on distinct indexed source states to preserve path IDs.
        a=minimize(s);a.update(group=group,index=i);verify_path(a);rows.append(a)
    return rows

def epsilon_coverage():
    # All labelled local erasure inputs (2 active agents + up to 2 external agents).
    # Fix eraser and binary type or epsilon pair; enumerate every partial matching.
    c=Counter();seen=set();cases=[]
    for k in ('gamma','delta','epsilon'):
        for n in range(3):
            for tail in product(('gamma','delta','epsilon'),repeat=n):
                kinds=(k,'epsilon')+tail
                ports=[(a,p) for a,t in enumerate(kinds,1) for p in range(ARITY[t]+1) if (a,p) not in ((1,0),(2,0))]
                for es in matchings(ports,True):
                    u=Universe(capacity=256,fuel=1000000)
                    for t in kinds:u.new_agent(t)
                    u.connect((1,0),(2,0))
                    for p,q in es:u.connect(p,q)
                    key=canon(u)
                    if key in seen:continue
                    seen.add(key);v=fork(u);rule=v.rewrite(1,2);c[rule]+=1
                    # Native inverse recovered by exact canonical match.
                    inv,ic=epsilon_inverse(v);assert key in inv,(u.state(),v.state())
                    c['inverse_records']+=len(inv);c['labelled_inverse']+=ic['labelled'];c['cases']+=1
                    c['free_preserved']+=freeports(u)==freeports(v);assert freeports(u)==freeports(v)
                    c['parity_preserved']+=len(u.agents)%2==len(v.agents)%2
    return dict(c)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='epsilon':
        r=epsilon_coverage();json.dump(r,open('g103_epsilon.json','w'));print(r)
    else:
        r=run();json.dump(r,open('g103_cores.json','w'),separators=(',',':'));print(Counter((len(x['initial']['agents']),len(x['core']['agents'])) for x in r));print(Counter(x['status'] for x in r))
