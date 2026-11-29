"""Long native recurrence replay using port-preserving boundary maps.
These selected periods are deliberately not claims of scheduler-independent boundedness.
"""
from g101_validate import *
from genesis_kernel import digest

def long_run(row,periods=128):
    s=row['search']['initial'];w=next(w for w in row['search']['returns'] if w['length']==16);t=fresh(s);u=fresh(s);root=canon(t);c=Counter();peak=len(u.agents);records=[];born=consumed=0
    for i in range(periods):
        m=mapping(t,u);assert m and verify_mapping(t,u,m);v=fresh(s);ids=dict(m);before=len(u.agents);first=set(u.agents)
        for p in w['pairs']:
            q=tuple(sorted(ids[x] for x in p));start_v=v.next_id;start_u=u.next_id;rule=v.rewrite(*p);ev=native_step(u,q);assert ev['rule']==rule
            ids.update({x:start_u+x-start_v for x in range(start_v,v.next_id)})
            assert verify_mapping(v,u,{x:ids[x] for x in v.agents});c[rule]+=1;born+=len(ev['born']);consumed+=len(ev['consumed']);peak=max(peak,len(u.agents))
        assert canon(u)==root and len(u.agents)==before
        records.append(dict(period=i+1,agents=len(u.agents),original_survivors=len(first&set(u.agents)),digest=digest(u.state())))
    assert born==consumed and len(u.agents)==len(t.agents)
    return dict(index=row['index'],periods=periods,rewrites=sum(c.values()),rules=dict(c),initial_agents=len(t.agents),peak=peak,final_agents=len(u.agents),births=born,consumptions=consumed,records=records,terminal=u.state())

def run():
    rows=files('g101_mutations_');return [long_run(next(r for r in rows if r['index']==i)) for i in (19,32)]
if __name__=='__main__':
    rows=run();json.dump(rows,open('g101_long.json','w'),separators=(',',':'));print([{k:v for k,v in r.items() if k not in ('records','terminal')} for r in rows])
