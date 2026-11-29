"""Longer lifetime search and independent native recurrence controls."""
from g121_slots import *
from g118_cycle import cycle_step
from g114_return import correspondence

def repeat_fixed(cert,periods=64):
    initial=clone(cert['initial']);u=clone(initial);ref=clone(initial);mapping={int(a):int(b) for a,b in cert['mapping'].items()};ids={a:a for a in u.agents};events=[];count=0;peak=len(u.agents)
    for p in cert['trace']:
        n=ref.next_id;ref.rewrite(*p);events.append((p,list(range(n,ref.next_id))))
    assert verify_mapping(initial,ref,mapping)
    for _ in range(periods):
        start=set(u.active_pairs());used=set()
        for p,birth in events:
            q=tuple(sorted(ids[a] for a in p));n=u.next_id;u.rewrite(*q);used.add(q);count+=1
            for a in p:del ids[a]
            for a,b in zip(birth,range(n,u.next_id)):ids[a]=b
            assert not passive(u)[0];peak=max(peak,len(u.agents))
        assert start<=used;ids={a:ids[b] for a,b in mapping.items()};assert verify_mapping(initial,u,ids)
    g=clone(initial);cy=mixed_cycle(g);growth=0
    if cy:
        for _ in range(32):cy,p=cycle_step(g,cy);growth+=1
        assert len(g.agents)==len(initial.agents)+2*growth
    return dict(periods=periods,rewrites=count,peak=peak,growth_steps=growth,growth_population=len(g.agents))

def inherited_controls(solver):
    rows=[]
    for r in read('g115_certificates.json')['rows']:
        u=clone(r['initial']);v=clone(u);st=[v.agents.copy()];ev=[]
        for e in r['period']:
            p=e['pair'];n=v.next_id;v.rewrite(*p);st.append(v.agents.copy());ev.append((p,list(range(n,v.next_id))))
        m=correspondence(u,v);script,names=encode(st,ev,m,False,pin=u);s,model=solver.run(script,names,timeout=10000);assert s=='sat';_,_,cert=materialize(st,ev,m,model);assert cert['initial']==u.state() or canon(clone(cert['initial']))==canon(u)
        cf,_=solver.run(*encode(st,ev,m,True,pin=u),timeout=10000);assert cf=='unsat'
        rows.append(dict(status=s,cyclefree=cf,initial=u.state(),trace=cert['trace']))
    return rows

def experiment():
    solver=Solver();base=read('g121_slots.json')['rows'];rows=[];stats=Counter();seen=set();controls=inherited_controls(solver)
    for r in base:
        if r['unrestricted']!='sat':continue
        cert=r['unrestricted_witness'];k=canon(clone(cert['initial']));stats['base_witnesses']+=1
        if k not in seen:seen.add(k);stats['base_distinct']+=1
        x=repeat_fixed(cert);stats['base_periods']+=x['periods'];stats['base_rewrites']+=x['rewrites'];stats['base_growth_steps']+=x['growth_steps'];rows.append(dict(kind='base',certificate=cert,replay=x))
    # Complete the 8 possible single-slot delays for all 432 base lifetime assignments.
    delayed=[]
    for i,r in enumerate(base):
        for slot in product(('d','g'),range(4)):
            st,ev,m=template(tuple(r['order']),r['g'],r['d'],extra=(slot,));script,names=encode(st,ev,m,True);s,model=solver.run(script,names,timeout=3000);stats['delay_templates']+=1;stats['delay_'+s]+=1;z=dict(base=i,slot=slot,population=[len(a) for a in st],cyclefree=s)
            if s=='sat':
                u,trace,cert=materialize(st,ev,m,model);assert not any(cert['mixed_cycles']);t=transducer(u,trace);c=exact(phase_graph(t),t['weights']);cert['compensation']=c;z['certificate']=cert;stats['delay_'+c['status']]+=1
                if c['status']=='bounded':cert['quotient']=quotient(u,limit=2048,bound=128)
            delayed.append(z)
        if i%48==47:print('delayed',i+1,dict(stats),flush=True)
    return dict(stats=dict(stats),controls=controls,replays=rows,delayed=delayed)
if __name__=='__main__':
    z=experiment();write('g121_extended.json',z);print(z['stats'],flush=True)
