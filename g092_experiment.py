import json
from pathlib import Path
from random import Random
from g092_demand import *
from g091_experiment import trees,independent_count
from g064_recurrence import canon
ROOT=Path(__file__).resolve().parent

def literal_job(tree,reserve=1,jobs=1):
    u,m=job_world(tree,reserve,jobs,True);expected=job_audit(tree,reserve,jobs,True,True);target=canon(Universe.from_state(expected['terminal']));counts=[0,0];visits=0
    def go(v):
        nonlocal visits
        visits+=1;ps=v.active_pairs()
        for p in ps:
            for target_id,blocked in ((m['A'],[m['B']]+m['K']+m['L']),(m['root'],[m['A'],m['B']]+m['W']+m['J']+m['K']+m['L'])):
                if target_id in p:
                    g=next(x for x in p if x!=target_id)
                    if any(a in v.agents for a in blocked) or v.agents[g]!='gamma' or v.wires.get((g,1))!=(g,2):counts[1]+=1;return
        if not ps:
            counts[0 if canon(v)==target and v.tick==expected['rewrites'] else 1]+=1;return
        for p in ps:
            q=Universe.from_state(v.state());q.rewrite(*p);go(q)
    go(u);return dict(orders=counts[0],rejected=counts[1],visits=visits)

def checked(a):
    assert a['orders'] and not any(a.get(k,0) for k in ('unsafe','wrong','bounded')),a
    assert a['initial_agents']+a['births']-a['consumed']==a['final_agents'];return a

def experiment():
    rng=Random(9201);ts=[t for n in range(1,4) for t in trees(n)]+rng.sample(list(trees(4)),64)
    selectors=[];controls=[];jobs=[]
    for i,t in enumerate(ts):
        reserve=1+i%3;rows=[checked(audit(t,m,reserve,trace=i==0)) for m in MODES];d,h,w=rows
        assert d['environment_signature']==h['environment_signature']==w['environment_signature'];assert d['resource_enabled_ticks']==[1] and not h['resource_used'] and h['connected_retention'] and w['resource_enabled_ticks']==[1+3*reserve]
        assert d['orders']==independent_count(r.model(t)[0]);assert w['orders']==d['orders']*2**reserve;selectors.extend(rows)
        a=audit(t,'work',reserve,control='bypass');assert not a['orders'] and a['unsafe'] and not a['bounded'];controls.append(a)
        job_count=1+i%4;pair=[checked(job_audit(t,reserve,job_count,busy,trace=i==0)) for busy in (False,True)];idle,busy=pair
        assert idle['environment_signature']==busy['environment_signature'];assert busy['release_tick']==3*(reserve+job_count)+1 and busy['orders']==d['orders']*2**(reserve+job_count);jobs.extend(pair)
    print('selectors',len(selectors),'controls',len(controls),'jobs',len(jobs),flush=True)
    scaling=[]
    for n in (1,2,4,8,16,32,64,128):
        t=r.R(r.D(r.H(r.D()),r.F));a=checked(job_audit(t,n,n,True,trace=n in (1,128)));b=checked(job_audit(t,n,n,False));assert a['environment_signature']==b['environment_signature'];scaling.extend([a,b]);print('scale',n,a['orders'],a['states'],flush=True)
    literal=[]
    for t,reserve,job_count in ((r.D(),1,1),(r.R(r.D()),2,1),(r.D(r.H(r.D()),r.R(r.D())),1,2),(r.E,2,2)):
        a=literal_job(t,reserve,job_count);b=job_audit(t,reserve,job_count);assert a['orders']==b['orders'] and not a['rejected'];literal.append(dict(tree=t,reserve=reserve,jobs=job_count,**a))
    result=dict(objective='G-092',selectors=selectors,controls=controls,jobs=jobs,scaling=scaling,literal=literal,runtime_host_graph_edits=0)
    (ROOT/'g092_results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
if __name__=='__main__':
    a=experiment()
    for k in ('selectors','controls','jobs','scaling','literal'):
        rows=a[k];print(k,len(rows),{c:sum(x.get(c,0) for x in rows) for c in ('orders','states','unsafe','visits','rejected')},flush=True)
