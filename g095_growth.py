"""A self-propagating mixed redex proves unbounded native growth.
If G_i--D_j is an auxiliary cross-wire of an active gamma/delta pair,
commutation creates active D_i,G_j, joined also at auxiliary j,i.
No additional law, scheduler changes, or graph edits are needed.
"""
import json
from collections import Counter
from genesis_kernel import Universe
from g064_recurrence import native_step,canon

def motifs(u):
    for a,b in u.active_pairs():
        if {u.agents[a],u.agents[b]}!={'gamma','delta'}:continue
        if u.agents[a]=='delta':a,b=b,a
        for i in (1,2):
            q=u.wires.get((a,i))
            if q and q[0]==b and q[1] in (1,2):yield (a,b,i,q[1])

def propagate(u,m):
    a,b,i,j=m;start=u.next_id;ev=native_step(u,tuple(sorted((a,b))))
    p=start+i-1;r=start+2+j-1
    assert u.agents[p]=='delta' and u.agents[r]=='gamma'
    assert u.wires[(p,0)]==(r,0) and u.wires[(p,j)]==(r,i)
    return (r,p,i,j),ev

def find(s,steps=64):
    u=Universe.from_state(s);u.capacity=max(512,len(u.agents)+2*(steps+128));u.fuel=steps+128;start=u.state();trace=[]
    for i in range(steps+1):
        m=next(motifs(u),None)
        if m:
            prefix=u.state();p0=len(u.agents);log=[];initial_motif=m
            for _ in range(128):
                m,ev=propagate(u,m);log.append(ev)
            assert len(u.agents)==p0+256
            return dict(status='unbounded_witness',prefix_steps=i,prefix_population=p0,initial=start,prefix=prefix,motif=initial_motif,trace=trace,growth_trace=log,terminal=u.state())
        if i==steps:break
        p=next((p for p in u.active_pairs() if {u.agents[x] for x in p}=={'gamma','delta'}),None)
        if p is None:break
        trace.append(native_step(u,p))
    return dict(status='no_motif_in_walk',steps=len(trace),initial=start,trace=trace,terminal=u.state())

def experiment():
    inherited=json.load(open('g094_general.json'))['cycle_entries'];scaffold=json.load(open('g094_register.json'))['witnesses']
    new=[r for n in (4,6,8) for r in json.load(open(f'g095_search_{n}.json'))['witnesses']]
    rows=[];seen=set()
    for group,entries,key in [('inherited',inherited,'entry'),('scaffold',scaffold,'initial'),('new',new,'entry')]:
        for i,r in enumerate(entries):
            s=r[key];k=canon(Universe.from_state(s));duplicate=k in seen;seen.add(k)
            rows.append(dict(group=group,index=i,duplicate=duplicate,**find(s)))
    return rows
if __name__=='__main__':
    rows=experiment();print(Counter((r['group'],r['status']) for r in rows));print(Counter(r.get('prefix_steps') for r in rows));open('g095_growth.json','w').write(json.dumps(rows,separators=(',',':'))+'\n')
