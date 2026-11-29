"""Connected emitter extensions and native interface accounting (G-186)."""
from g185_closure import *
from itertools import combinations,product

def disconnect(u,a,b):
    assert u.wires[a]==b;del u.wires[a];del u.wires[b]

def extensions():
    roots=read('g185_closure.json')['emitters'];seen=set();out=[];raw=0
    for i,row in enumerate(roots):
        p=Universe.from_state(row['initial']);edges=[tuple(map(tuple,w)) for w in row['initial']['wires']]
        for j,(a,b) in enumerate(edges):
            for kinds in product(ARITY,repeat=2):
                for pairs in matchings([a,b]+[(5+k,l) for k,s in enumerate(kinds) for l in range(ARITY[s]+1)],False):
                    u=Universe.from_state(p.state());disconnect(u,a,b)
                    for s in kinds:u.new_agent(s)
                    for x,y in pairs:u.connect(x,y)
                    if len(rooted(u,1)[1])!=6:continue
                    raw+=1;key=canon(u)
                    if key in seen:continue
                    seen.add(key);out.append(dict(emitter=i,cut=j,kinds=kinds,initial=u.state()))
    return raw,out

def classify(u,limit=48,popcap=64):
    seen={canon(u):0};trace=[];peak=len(u.agents)
    for _ in range(limit):
        ps=u.active_pairs()
        if not ps:return dict(status='inert' if u.agents else 'extinct',trace=trace,final=u.state(),peak=peak)
        if len(u.agents)+2>popcap:return dict(status='popcap',trace=trace,final=u.state(),peak=peak)
        p=ps[0];u.rewrite(*p);trace.append(list(p));peak=max(peak,len(u.agents));k=canon(u)
        if k in seen:return dict(status='cycle',trace=trace,cycle=[seen[k],len(trace)],final=u.state(),peak=peak)
        seen[k]=len(trace)
    return dict(status='stepcap',trace=trace,final=u.state(),peak=peak)

def screen(row,rounds=12,popcap=64):
    root=Universe.from_state(row['initial']);u=Universe.from_state(row['initial']);seen={canon(u):0};trace=[];hits=[];maxcomp=1;status='roundcap';r=0
    for i in range(1,rounds+1):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='popcap';break
        for p in ps:
            u.rewrite(*p);trace.append(list(p));cs=components(u);maxcomp=max(maxcomp,len(cs))
            if len(cs)>1:
                for ids in cs:
                    if len(ids)==6 and mapping(root,component(u,ids)):
                        others=[component(u,s) for s in cs if s!=ids];hits.append(dict(step=len(trace),parent=sorted(ids),other=[x.state() for x in others]));break
        r=i;k=canon(u) if len(u.agents)<=32 else None
        if k is not None and k in seen:status='cycle';break
        if k is not None:seen[k]=r
    return dict(status=status,rounds=r,trace=trace,final=u.state(),hits=hits,maxcomp=maxcomp)

def run():
    raw,rows=extensions();print('raw, unique',raw,len(rows),flush=True)
    for i,row in enumerate(rows):
        row.update(screen(row))
        if i%200==0:print(i,flush=True)
    print(collections.Counter(r['status'] for r in rows),sum(len(r['trace']) for r in rows),sum(len(r['hits']) for r in rows),flush=True)
    cache={}
    for r in rows:
        for h in r['hits']:
            for o in h['other']:
                u=Universe.from_state(o);key=canon(u)
                if key not in cache:cache[key]=dict(initial=o,**classify(u))
    print('outputs',collections.Counter(v['status'] for v in cache.values()),flush=True)
    return dict(raw=raw,rows=rows,outputs=list(cache.values()))
if __name__=='__main__':
    z=run();open('g186_extensions.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
