"""Native recurrence and causal population certification for connected covers."""
import json,random
from collections import Counter
import networkx as nx
from g147_cover import *
from g123_routing import fixed_transducer
from g119_period import phase_graph,maximum_ideal
from g136_cores import extrema,components
from g135_certify import instantiate
from g135_identity import State

def witness(core,x,k):
    b,tr,m=setup(core);u,labels=lift(b,x);initial=u.state();startlabels=labels.copy();trace=[];cross=0;peaks=[len(u.agents)];y=x
    for j in range(k):
        raw,c,(st,steps,v,end)=sweep(b,tr,m,y,True);cross+=c
        _,local=lift(b,y);ids={local[a]:labels[a] for a in local}
        for q in steps:
            p=tuple(sorted(ids[a] for a in q));n=u.next_id;rule=u.rewrite(*p);trace.append(p);peaks.append(len(u.agents))
            # local allocation IDs are monotonically increasing, replay both.
            if rule=='gamma-delta':
                z=max(ids)+1;ids.update({z+i:n+i for i in range(4)})
        y,g,_=gauge(b,raw);labels={(a,s):ids[end[a,s^g[a]]] for a in b.agents for s in range(2)}
        assert mapped(lift(b,y)[0],u,{local[a]:labels[a] for a in local})
    assert y==x;mapping={startlabels[a]:labels[a] for a in labels};assert mapped(clone(initial),u,mapping)
    return dict(initial=initial,trace=trace,mapping=mapping),cross,max(peaks)

def certify(core,x,k,seed):
    w,cross,peak=witness(core,x,k);u=clone(w['initial']);assert len(components(u))==1
    t=fixed_transducer(u,w['trace'],w['mapping']);g=phase_graph(t);weights=t['weights'];gain,ideal=maximum_ideal(g,weights);scc=list(nx.strongly_connected_components(g));assert gain==0 and nx.is_strongly_connected(g),(gain,[len(a) for a in scc])
    hi=extrema(g,weights);lo=extrema(g,[-v for v in weights]);a,sa=instantiate(w,hi['counts']);b,sb=instantiate(w,lo['counts']);N=len(u.agents);assert len(a.agents)==N+hi['extra'] and len(b.agents)==N-lo['extra']
    ev,_=reference(dict(witness=w,initial_population=N),max(32,max(hi['counts'])+1,max(lo['counts'])+1));lookup={frozenset(p):e for e,p in ev.items()};s=State(u);rng=random.Random(seed);pmax=N;pmin=N;opts=0;mix=0
    for j in range(512):
        ps=s.active();assert ps and all(p in lookup for p in ps);opts+=len(ps);p=rng.choice(list(ps));s.step(ps[p],lookup[p]);pmax=max(pmax,len(s.u.agents));pmin=min(pmin,len(s.u.agents));assert len(b.agents)<=len(s.u.agents)<=len(a.agents);assert len(components(s.u))==1
    return dict(voltage=x,voltage_period=k,witness=w,initial=N,minimum=len(b.agents),maximum=len(a.agents),phase_count=len(weights),phase_edges=[[a,b,d] for a,b,d in g.edges(data='lag')],weights=weights,scc=len(scc),gain=gain,reference_peak=peak,cross_sheet_interactions=cross,max_cert=hi,min_cert=lo,max_sequence=sa,min_sequence=sb,random_steps=512,random_peak=pmax,random_min=pmin,enabled_checks=opts,reference_periods=max(32,max(hi['counts'])+1,max(lo['counts'])+1))

def orbits(row):
    xs=[0];cs=row['columns']
    for x in row['stable_basis']:xs += [y^x for y in xs]
    seen=set();os=[]
    for x in sorted(xs):
        if x in seen:continue
        o=[];y=x
        while y not in seen:o.append(y);seen.add(y);y=xor_map(cs,y)
        assert y==x;os.append(o)
    return os

def main():
    data=json.load(open('g147_cover.json'))['rows'];cores=json.load(open('g136_cores.json'))['rows'];out=[];summary=[]
    for r,c in zip(data,cores):
        os=orbits(r);hist=Counter(map(len,os));summary.append(dict(id=r['id'],orbit_hist=dict(hist),nonzero_patterns=sum(map(len,os))-1));print(r['id'],dict(hist),flush=True)
        for k in sorted(hist):
            x=next((o[0] for o in os if len(o)==k and o[0]),None)
            if x is None:continue
            z=certify(c['core'],x,k,147000+len(out));out.append(dict(id=r['id'],**z));print('cert',k,z['minimum'],z['maximum'],z['phase_count'],flush=True)
            json.dump(dict(rows=out,orbits=summary),open('g147_recur.json','w'),indent=2)
if __name__=='__main__':main()
