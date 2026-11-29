"""Unrestricted terminal controls and finite event-ideal exhaustive validation."""
from g119_synthesis import *

def exhaustive(u,trace):
    c,t,r=trace_data(u,trace);N=len(trace);count=0;edges=0;seen={};states=0
    def go(v,done):
        nonlocal count,edges,states
        k=frozenset(done)
        if k in seen:assert seen[k]==v.graph();return
        seen[k]=v.graph();states+=1
        for i in range(N):
            if i in done:continue
            a=ready(v,r.events[i]);b=c.parents[i]<=done;assert a==b;count+=1
            if b:
                w=Run(u,t);w.u=clone(v.u);w.ids=dict(v.ids);w.events=list(v.events);w.execute(r.events[i]);edges+=1;go(w,done|{i})
    go(Run(u,t),set())
    expected=sum(all(not(mask>>i&1) or all(mask>>j&1 for j in c.parents[i]) for i in range(N)) for mask in range(1<<N));assert states==expected
    return dict(states=states,edges=edges,checks=count,events=N)

def experiment():
    c=Counter();rows=[];data=read('g119_synthesis.json')['rows'];selected=Counter()
    for i,r in enumerate(data):
        if r['path']['status']!='terminal' or selected[r['n']]>=2:continue
        selected[r['n']]+=1;u=clone(r['initial']);q=quotient(u,limit=256,bound=64);f=full(u,limit=1024,bound=128) if q['status'].startswith('bounded') else None
        c['controls']+=1;c[q['status']]+=1
        if f is not None:assert q['peak']==f['peak'];c['peak_matches']+=1;c['full_states']+=f['stats']['states'];c['quotient_nodes']+=q['nodes'];c['quotient_arcs']+=len(q['arcs'])
        rows.append(dict(index=i,quotient=q,full=f))
    checks=[]
    for i,r in enumerate(read('g118_survey.json')['rows']):
        if not 4<=len(r['path']['trace'])<=10 or i%11:continue
        z=exhaustive(clone(r['initial']),r['path']['trace']);c.update(z);checks.append(dict(index=i,**z))
        if len(checks)>=40:break
    c['exhaustive_roots']=len(checks)
    return dict(stats=dict(c),controls=rows,exhaustive=checks)
if __name__=='__main__':
    z=experiment();write('g119_controls.json',z);print(z['stats'])
