"""Reproducible finite reserve-feedback experiments."""
import json,random
from itertools import product
from pathlib import Path
from g093_feedback import *


def literal(depths):
    """Independent full-tree enumeration without boundary factorization."""
    u,c,r,st=variable_world(depths);count=0;visits=0
    endticks=[];t=0
    for k in depths:t+=3*k+3;endticks.append(t)
    def visit(v):
        nonlocal count,visits
        visits+=1;ps=v.active_pairs()
        for i,(w,s,aj) in enumerate(st):
            if any(w in p for p in ps):
                assert v.tick==(0 if i==0 else endticks[i-1]);q=next(p for p in ps if w in p);g=next(x for x in q if x!=w)
                assert loop(v,g) and loop(v,v.wires[(w,1)][0]) and len(ps)==1
            if any(s in p for p in ps):
                assert v.tick==(1 if i==0 else endticks[i-1]+1);assert w not in v.agents
        if not ps:
            assert v.tick==endticks[-1] and len(v.agents)==2 and all(loop(v,a) and (a,0) not in v.wires for a in v.agents);count+=1;return
        for p in ps:z=clone(v);z.rewrite(*p);visit(z)
    visit(u);return dict(depths=list(depths),orders=count,visits=visits)


def experiment():
    fixed=[audit(n,trace=n in (1,2,16,128)) for n in (1,2,4,8,16,32,64,128)]
    # All sequences of depths 1..3 through length 3, plus larger seeded stock environments.
    variable=[variable_audit(d,trace=len(d)==2) for n in (1,2,3) for d in product(range(1,4),repeat=n)]
    rng=random.Random(930);large=[variable_audit([rng.randint(1,4) for _ in range(n)],trace=True) for n in (8,16,32,64)]
    controls=[]
    for n in (1,2,4,8,16):
        for mode in ('idle','empty'):controls.append(audit(n,mode=mode,trace=n==4))
        for m in range(n):controls.append(audit(n,missing=m,trace=n==4))
        for b in range(n-1):controls.append(audit(n,bypass=b,trace=n==4))
    # Paired variable stock controls: idle vs complete, and every deprivation site.
    for d in ((1,2,3),(3,1,2,4),(2,4,1,3,2,1,4,3)):
        controls.append(variable_audit(d,mode='idle',trace=True))
        for m in range(len(d)):controls.append(variable_audit(d,missing=m,trace=True))
    literal_rows=[literal(d) for d in ((1,),(2,),(1,1),(1,2),(2,1),(1,1,1),(3,2))]
    for a in fixed+variable+large:
        assert a['completed']==len(a['records']) and a['stalled'] is None
    for a in variable+large:
        d=a['depths'];assert a['orders']==5**len(d)*2**(sum(d)-len(d)) and a['rewrites']==3*(sum(d)+len(d))
    for a in controls:
        assert a['stalled'] is not None
        if a['stalled']=='deprived':assert a['completed']==a['missing']
        if a['stalled']=='unsafe_bypass':assert a['completed']==a['bypass'] and a['orders']==0
    return dict(fixed=fixed,variable=variable,large=large,controls=controls,literal=literal_rows)

if __name__=='__main__':
    d=experiment();Path('g093_results.json').write_text(json.dumps(d,indent=2)+'\n');print({k:len(v) for k,v in d.items()})
