"""Four native four-agent renewable constructors; finite blocks with delayed erasure."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
from g134_demo import mapped
from g143_guard import clone
from g153_postpone import postpone

def seed(i,j):
    u=Universe(capacity=20000,fuel=1000000);a=u.new_agent('gamma');b=u.new_agent('delta');c=u.new_agent('epsilon');d=u.new_agent('epsilon')
    u.connect((a,0),(b,0));u.connect((a,i),(b,j));u.connect((a,3-i),(c,0));u.connect((b,3-j),(d,0));return u

def boundary(u,i,j,root):
    assert len(u.agents)==4
    a=next(a for a,s in u.agents.items() if s=='gamma');b=next(a for a,s in u.agents.items() if s=='delta')
    c=u.wires[a,3-i][0];d=u.wires[b,3-j][0];assert mapped(root,u,{1:a,2:b,3:c,4:d});return (a,b,c,d)

def reference(u,i,j,n,reverse=False):
    r=clone(u);root=seed(i,j);tr=[];peak=len(r.agents);turnovers=0
    for k in range(n):
        a,b,c,d=boundary(r,i,j,root);old=set(r.agents);q=tuple(sorted((a,b)));assert r.rewrite(*q)=='gamma-delta';tr.append(q);peak=max(peak,len(r.agents))
        for h in range(3):
            ps=[q for q in r.active_pairs() if any(r.agents[x]=='epsilon' for x in q)];assert ps
            q=ps[-1] if reverse else ps[0];rule=r.rewrite(*q);assert rule in ('delta-epsilon','gamma-epsilon','epsilon-epsilon');tr.append(q);peak=max(peak,len(r.agents))
        boundary(r,i,j,root);assert not old&set(r.agents);turnovers+=1
    return tr,r,peak,turnovers

def run(i,j,batches=(1,2,4,8,16,32,64,128)):
    u=seed(i,j);r0=clone(u);rows=[];cycles=0;full_trace=[];peak=4
    for n in batches:
        tr,r,p,t=reference(u,i,j,n,reverse=bool(n%2));z=postpone(u,tr,True,True);assert z['postponed_final']==4+2*n and z['postponed_peak']==4+2*n and z['reference_peak']==6
        assert z['binary_erasures']==2*n and z['epsilon_annihilations']==n and z['binary_steps']==n
        full_trace.extend(z.pop('trace'));u=clone(z.pop('output'));z.pop('reference_output');boundary(u,i,j,r0);cycles+=n;peak=max(peak,z['postponed_peak']);z.update(batch=n,cycles_completed=cycles);rows.append(z)
    # An independently executed chronological replay of the single growing-peak schedule.
    v=clone(r0);actual_peak=4
    for q in full_trace:v.rewrite(*q);actual_peak=max(actual_peak,len(v.agents))
    assert v.state()==u.state() and actual_peak==peak
    return dict(orientation=[i,j],root=r0.state(),batches=rows,cycles=cycles,native_steps=len(full_trace),peak=peak,trace=full_trace,final=u.state())

def main():
    rows=[run(i,j) for i in (1,2) for j in (1,2)]
    Path('g153_recycle.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n');print('cycles',sum(r['cycles'] for r in rows),'native steps',sum(r['native_steps'] for r in rows),'peaks',[r['peak'] for r in rows],flush=True)
if __name__=='__main__':main()
