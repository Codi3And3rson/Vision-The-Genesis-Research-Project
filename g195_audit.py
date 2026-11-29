"""Replay screen histories, verify recurrent lineages, compare inverse suffixes to forward enumeration."""
from g195_research import *

def replay_screen(r):
    u=Universe.from_state(r['initial']);pos=0;hist={canon(u):0}
    for n in range(1,r['rounds']+1):
        ps=u.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:pos+len(ps)]
        for p in ps:u.rewrite(*p);pos+=1
        if len(u.agents)<=32:
            k=canon(u)
            if k in hist:assert r['status']=='cycle' and r['cycle']==[hist[k],n] and n==r['rounds']
            else:hist[k]=n
    assert pos==len(r['trace']) and u.state()==r['final'];return u

def capacity_cert(u,certs,trace,final):
    """Check both individual round-fair, connected, complete-turnover cycles and combined endpoint."""
    cs=components(u);assert len(cs)==len(certs)==2;stats=Counter()
    for ids,c in zip(cs,certs):
        v=Universe.from_state(c['initial']);root=canon(v);old=set(v.agents);assert mapping(component(u,ids),v);pos=0
        for end in c['rounds']:
            ps=v.active_pairs();assert [list(p) for p in ps]==c['trace'][pos:end]
            for p in ps:v.rewrite(*p);pos+=1;assert len(components(v))==1
        assert pos==len(c['trace']) and v.state()==c['final'] and canon(v)==root and not old&set(v.agents)
        stats['isolated_steps']+=pos
    v=Universe.from_state(u.state());old=set(v.agents)
    for p in trace:v.rewrite(*p);assert len(components(v))==2
    assert v.state()==final and canon(v)==canon(u) and not old&set(v.agents);stats['combined_steps']+=len(trace);stats['capacity_two']+=1
    return stats

def audit_screen(z):
    stats=Counter();old=read('g194_evidence.json');a=read('g194_audit.json');profiles={p['index']:p for p in z['profiles']}
    for x in a['lineages']:
        r=old['screen'][x['index']];u=replay_screen(r);p=split_profile(r);assert json.loads(json.dumps(dict(index=x["index"],**p)))==profiles[x["index"]];assert len(p['events'])==1 and p['first']['rule']=='delta-delta'
        stats.update(capacity_cert(u,x['certificates'],x['combined_trace'],x['combined_final']));stats['inherited_construction_steps']+=len(r['trace'])
    seen={canon(ready(r['initial'])) for r in old['screen']}
    for group in ('extended','grafts'):
        for r in z[group]:
            u=replay_screen(r);stats[group+'_replays']+=1;stats[group+'_steps']+=len(r['trace'])
            if group=='extended':assert canon(ready(r['initial']))==canon(ready(old['screen'][r['index']]['initial']))
            else:
                k=canon(ready(r['initial']));assert k not in seen;seen.add(k)
                # Verify the second graft exactly, not only its final topology.
                w=ready(old['screen'][r['source']]['initial']);x,y,f=r['graft'];x=tuple(map(tuple,x));y=tuple(map(tuple,y));cut(w,x);cut(w,y);yy=y[::-1] if f else y;w.connect(x[0],yy[0]);w.connect(x[1],yy[1]);assert w.state()==r['initial']
            if r['lineage']:
                c=r['lineage'];stats.update(capacity_cert(u,c['certs'],c['trace'],c['final']));stats['new_two_lineage']+=1
    return dict(stats)

def audit_search(z):
    rows=[]
    for r in z['searches']+z['adaptive']+z['controls']:
        x=suffix_audit(r);rows.append(x);print('suffix audit',len(rows),x,flush=True)
    return rows
if __name__=='__main__':
    s=audit_screen(read('g195_screen.json'));print('screen audit',s,flush=True)
    a=audit_search(read('g195_search.json'));open('g195_audit.json','w').write(json.dumps(dict(screen=s,suffixes=a),separators=(',',':'))+'\n')
