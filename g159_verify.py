"""Independent physical-donor search. No strand transport or target canonical test.
The donor is grafted into a chosen initial wire. Preserve every donor agent;
forbid a mixed interaction touching it by the permanent principal-lock theorem.
"""
from g159_search import *
from g143_guard import same
from g159_controls import inherited,fixtures

def physical(q,w,D,exact=False):
    # A fixed donor and fixed edge suffice: no donor event executes, so only
    # the two external ends matter, independently of its internal topology.
    u,_,O,d=lift(q,D,w,wires(D)[0]);e,=[e for e in wires(d) if u.wires[e[0]]!=e[1]];stats=collections.Counter();memo=set()
    def colored_key(u):
        unseen=set(u.agents);parts=[]
        def code(root):
            order=[root];mp={root:0};out=[]
            for x in order:
                row=[u.agents[x],x if x in O else 0]
                for i in range(3):
                    y,j=u.wires[x,i]
                    if y not in mp:mp[y]=len(order);order.append(y)
                    row.append((mp[y],j))
                out.append(tuple(row))
            return tuple(out),set(order)
        while unseen:
            x=min(unseen);c,part=code(x);unseen-=part
            fixed=part&O
            parts.append(code(min(fixed))[0] if fixed else min(code(a)[0] for a in part))
        return tuple(sorted(parts))
    def dfs(u,m,a):
        # Memoize the actual grafted graph. Optional exact-label search; otherwise use a complete
        # port-preserving canonical code with individually fixed donor IDs.
        k=(m,a,tuple(sorted(u.agents.items())),tuple(wires(u))) if exact else (m,a,colored_key(u))
        if k in memo:stats['memo_hits']+=1;return
        memo.add(k);stats['states']+=1
        closed=u.wires[e[0]]==e[1]
        if not closed and (a==2 or any(i==0 or u.agents[x]!='delta' for x,i in (u.wires[t] for t in e))):stats['unclosable']+=1;return
        if m==8 and a==2:stats['endpoints']+=1;stats['closed_endpoints']+=closed;return
        for p in u.active_pairs():
            if set(p)&O:continue
            s,t=[u.agents[x] for x in p];mix=s!=t
            if mix and m==8 or not mix and (s!='delta' or a==2):continue
            if mix and any(u.wires[(x,i)][0] in O for x in p for i in (1,2)):stats['mixed_rejections']+=1;continue
            v=clone(u);v.rewrite(*p);stats['steps']+=1
            dfs(v,m+mix,a+int(not mix))
    dfs(u,0,0);return stats

def disconnected():
    # Closed 2-agent components only, since a closed trivalent component has
    # even population. Enumerate all matchings (not just active pairs).
    from g064_recurrence import matchings
    parts=[];seen=set()
    for kinds in itertools.product(('gamma','delta'),repeat=2):
        for es in matchings([(a,i) for a in (1,2) for i in range(3)],False):
            u=Universe(capacity=10000,fuel=1000000)
            for s in kinds:u.new_agent(s)
            for a,b in es:u.connect(a,b)
            if len(components(u))!=1:continue
            k=canon(u)
            if k not in seen:seen.add(k);parts.append(u)
    out=[];seen=set()
    for i,a in enumerate(parts):
        for b in parts[i:]:
            q,_=product(a,b);k=canon(q)
            if k in seen or set(q.agents.values())!={'gamma','delta'} or not q.active_pairs():continue
            seen.add(k);out.append(q)
    return out

def run():
    D=clone(load('g136_cores.json')['rows'][2]['min_state']);cases=load('g159_search.json')['cases'];stats=collections.Counter();disc=collections.Counter();rows=[]
    for j,r in enumerate(cases):
        q=clone(r['root']);w=tuple(map(tuple,r['mark']));z=physical(q,w,D);assert z['endpoints']==r['stats'].get('ledger_endpoints',0)==0;stats.update(z);stats['cases']+=1
        if (j+1)%500==0:print('physical',j+1,dict(stats),flush=True)
    for q in disconnected():
        disc['roots']+=1
        for w in candidates(q):
            z=physical(q,w,D);disc.update(z);disc['cases']+=1;rows.append(dict(root=q.state(),mark=w,stats=dict(z)))
    return dict(physical=dict(stats),disconnected=dict(disc),disconnected_cases=rows)
if __name__=='__main__':
    z=run();save('g159_verify.json',z);print(z['physical'],z['disconnected'],flush=True)
