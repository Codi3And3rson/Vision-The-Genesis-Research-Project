"""Verify terminal fates and combined fair recurrence for composed histories."""
from g201_audit import *

def terminal(z,j):
    A=ready(z['nodes'][j]);b=classify(A.state());s=b['screen']
    if b['status']=='extinct':return dict(node=j,status='extinct',initial=A.state(),prefix=s['trace'],boundary=s['final'],period=[],final=s['final'])
    if b['status']=='renewing':
        c=b['recurrence'];return dict(node=j,status='renewing',initial=A.state(),prefix=s['trace'],boundary=c['initial'],period=c['trace'],final=c['final'],rounds=c['rounds'])
    # Fair batches plus certified waste contractions. Record the complete trace;
    # independently verify each native event and ensure all active pairs at each
    # batch start are included in the batch before the next contraction.
    assert j==198
    u=ready(A.state());initial=u.state();trace=[];cache={};stats=Counter();hist={};rounds=[]
    for i in range(30):
        assert len(components(u))==1;k=canon(u)
        if k in hist:
            old,oldstate,oldround=hist[k];assert not {a for a,s in oldstate['agents']}&set(u.agents)
            return dict(node=j,status='waste_renewing',initial=initial,prefix=trace[:old],boundary=oldstate,period=trace[old:],final=u.state(),rounds=rounds[oldround:],prefix_rounds=rounds[:oldround],stats=dict(stats))
        hist[k]=(len(trace),u.state(),len(rounds));ps=u.active_pairs();assert ps and len(u.agents)+2*len(ps)<=256
        for p in ps:u.rewrite(*p);trace.append(list(p))
        mid=len(trace);contract(u,trace,stats,cache);assert len(components(u))==1
        rounds.append(dict(batch_end=mid,end=len(trace),pairs=len(ps)))
    raise AssertionError('terminal recurrence not found')

def terminal_audit(b):
    u=Universe.from_state(b['initial']);tr=b['prefix']+b['period'];p=len(b['prefix']);s=None
    for i,pair in enumerate(tr):
        if i==p:s=u.state()
        u.rewrite(*pair)
    if not b['period']:assert not u.agents;return len(tr)
    assert s is not None and canon(ready(s))==canon(ready(b['boundary'])) and canon(u)==canon(ready(b['boundary']))
    assert not set(a for a,_ in s['agents'])&set(u.agents)
    if b['status']=='waste_renewing':
        u=Universe.from_state(b['initial']);i=0
        for r in b['prefix_rounds']+b['rounds']:
            ps=u.active_pairs();assert [list(x) for x in ps]==tr[i:r['batch_end']]
            for x in ps:u.rewrite(*x);i+=1
            while i<r['end']:u.rewrite(*tr[i]);i+=1
            assert len(components(u))==1
        assert u.state()==b['final']
    return len(tr)

def capacities():
    z=read('g201_evidence.json');a=read('g201_audit.json');ts={j:terminal(z,j) for j in sorted({c['trunk_node'] for c in a['compositions']})};rows=[]
    for b in ts.values():terminal_audit(b)
    for c in a['compositions']:
        u=Universe.from_state(c['final']);trace=[];b=ts[c['trunk_node']];v,m=mapped_replay(u,b['initial'],set(c['trunk']),b['prefix'],trace);ids=set(m.values());lineages=[]
        if b['status']!='extinct':
            assert mapping(ready(b['boundary']),component(u,ids));lineages.append((ids,b['boundary'],b['period'],'trunk'))
        else:assert not ids
        for x in c['results']:
            assert x['status']!='unresolved'
            if x['status']=='extinct':assert not x['ids'];continue
            k=z['certs'][x['cert']];r=k['recurrence'];lineages.append((set(x['ids']),r['initial'] if r else component(u,set(x['ids'])).state(),r['trace'] if r else [],x['status']))
        boundary=u.state();prefix=len(trace);assert len(components(u))==len(lineages);after=[]
        for ids,s,t,status in lineages:
            if t:
                v,m=mapped_replay(u,s,ids,t,trace);new=set(m.values());assert not ids&new and mapping(ready(s),component(u,new))
            else:new=ids;assert not component(u,ids).active_pairs()
            after.append(dict(status=status,ids=sorted(new),period=len(t)))
        assert canon(u)==canon(ready(boundary)) and len(components(u))==len(lineages)
        rows.append(dict(path=c['path'],start=z['edges'][c['path'][0]]['source'],trunk=b['node'],terminal_status=b['status'],initial=c['final'],prefix_steps=prefix,period_steps=len(trace)-prefix,boundary=boundary,trace=trace,final=u.state(),capacity=len(lineages),lineages=after))
    out=dict(terminals=list(ts.values()),rows=rows);dump('g201_capacity.json',out);print('terminal',[(b['node'],b['status'],len(b['prefix']),len(b['period'])) for b in ts.values()]);print('capacity',[(r['start'],r['capacity'],r['prefix_steps'],r['period_steps']) for r in rows]);return out
if __name__=='__main__':capacities()
