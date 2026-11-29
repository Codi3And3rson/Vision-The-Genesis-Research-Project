"""Independent native edge replay and same-universe composition."""
from g201_research import *

def mapped_replay(u,ref,ids,trace,out):
    v=Universe.from_state(ref);m=mapping(v,component(u,set(ids)));assert m
    for p in trace:
        a,b=p;actual=[m[a],m[b]];na,nb=v.next_id,u.next_id
        assert u.rewrite(*actual)==v.rewrite(a,b);out.append(actual)
        m.update(zip(range(na,v.next_id),range(nb,u.next_id)))
    m={a:m[a] for a in v.agents};ids=set(m.values());assert verify_mapping(v,component(u,ids),m)
    return v,m

def audit(z):
    st=Counter()
    for e in z['edges']:
        u=Universe.from_state(e['initial']);assert mapping(ready(z['nodes'][e['source']]),u)
        for p in e['trace']:u.rewrite(*p);st['edge_steps']+=1
        assert u.state()==e['final'];cs=components(u);ids=set(e['child_ids']);assert ids in cs and mapping(ready(z['nodes'][e['target']]),component(u,ids))
        assert {frozenset(c) for c in cs if c!=ids}=={frozenset(x['ids']) for x in e['side']}
        for x in e['side']:
            b=z['certs'][x['cert']];assert x['status']==b['status'] and mapping(ready(b['initial']),component(u,set(x['ids'])))
        st['edges']+=1
    for b in z['certs']:
        s=b['screen'];u=Universe.from_state(s['initial']);pos=0
        for _ in range(s['rounds']):
            ps=u.active_pairs();assert [list(p) for p in ps]==s['trace'][pos:pos+len(ps)]
            for p in ps:u.rewrite(*p);pos+=1
        assert u.state()==s['final'] and pos==len(s['trace']);st['side_steps']+=pos;st[b['status']]+=1
        if b['status']=='extinct':assert not u.agents
        if b['status']=='nonempty_normal':assert u.agents and not u.active_pairs()
        if b['status']=='renewing':
            c=b['recurrence'];v=Universe.from_state(c['initial']);old=set(v.agents);pos=0
            assert mapping(u,v)
            for end in c['rounds']:
                ps=v.active_pairs();assert [list(p) for p in ps]==c['trace'][pos:end]
                for p in ps:v.rewrite(*p);assert len(components(v))==1
                pos=end
            assert v.state()==c['final'] and mapping(u,v) and not old&set(v.agents);st['recurrence_steps']+=pos
    for r in z['segments']:
        u=Universe.from_state(z['nodes'][r['root']]);pos=0
        for j in range(r['rounds']):
            ps=u.active_pairs();p2=ps[:len(r['trace'])-pos];assert [list(p) for p in p2]==r['trace'][pos:pos+len(p2)]
            for p in p2:u.rewrite(*p);pos+=1
        assert pos==len(r['trace']) and u.state()==r['final'];st['segment_steps']+=pos;st['segments']+=1
    assert graph_metrics(len(z['nodes']),z['edges'])==z['final']
    return dict(st)

def best_paths(z):
    # Finite observed graph only. Prefer maximum persistent emissions then short paths.
    E=z['edges'];N=len(z['nodes']);w=[sum(x['status'] in PERSIST for x in e['side']) for e in E];adj=[[] for _ in range(N)]
    for i,e in enumerate(E):adj[e['source']].append(i)
    assert not z['final']['productive_cycle_edges'],'productive cycle requires separate witness extraction'
    out=[]
    for a in z['parents']:
        best={a:(0,0,[])};q=deque([a]);queued={a}
        while q:
            b=q.popleft();queued.remove(b);s,c,t=best[b]
            for i in adj[b]:
                e=E[i];j=e['target'];v=(s+w[i],c-len(e['trace']),t+[i])
                if j not in best or v[:2]>best[j][:2]:
                    best[j]=v
                    if j not in queued:q.append(j);queued.add(j)
        val=max(best.values(),key=lambda x:x[:2]);
        if val[0]>=2:out.append(dict(start=a,emissions=val[0],path=val[2]))
    return out

def compose(z,path):
    es=[z['edges'][i] for i in path];u=ready(z['nodes'][es[0]['source']]);initial=u.state();ids=set(u.agents);out=[];siblings=[];checkpoints=[]
    for e in es:
        v,m=mapped_replay(u,e['initial'],ids,e['trace'],out);assert v.state()==e['final']
        ids={m[a] for a in e['child_ids']};assert mapping(ready(z['nodes'][e['target']]),component(u,ids))
        for x in e['side']:siblings.append(dict(ids={m[a] for a in x['ids']},cert=x['cert'],status=x['status']))
        assert {frozenset(c) for c in components(u)}=={frozenset(ids)}|{frozenset(x['ids']) for x in siblings};checkpoints.append(dict(end=len(out),trunk=sorted(ids),parts=len(components(u))))
    construction_steps=len(out);results=[];trunk_key=canon(component(u,ids))
    for x in siblings:
        b=z['certs'][x['cert']];status=x['status'];side=set(x['ids']);before=len(out)
        if status!='unresolved':
            v,m=mapped_replay(u,b['screen']['initial'],side,b['screen']['trace'],out);side=set(m.values())
            assert canon(v)==canon(ready(b['screen']['final']))
            if status=='renewing':
                c=b['recurrence'];old=set(side);v,m=mapped_replay(u,c['initial'],side,c['trace'],out);side=set(m.values());assert not old&side and mapping(v,component(u,side))
            elif status=='nonempty_normal':assert side and not component(u,side).active_pairs()
            else:assert not side
        results.append(dict(status=status,cert=x['cert'],ids=sorted(side),steps=len(out)-before))
    assert canon(component(u,ids))==trunk_key
    assert {frozenset(c) for c in components(u)}=={frozenset(ids)}|{frozenset(x['ids']) for x in results if x['ids']}
    return dict(path=path,initial=initial,trace=out,final=u.state(),construction_steps=construction_steps,checkpoints=checkpoints,results=results,trunk=sorted(ids),trunk_node=es[-1]['target'],restored=canon(ready(initial))==trunk_key)

def run():
    z=read('g201_evidence.json');st=audit(z);paths=best_paths(z);cs=[compose(z,r['path']) for r in paths];print('audit',st,flush=True);print('compositions',[(p['start'],p['emissions'],c['path'],c['construction_steps'],len(c['trace']),c['restored'],Counter(x['status'] for x in c['results'])) for p,c in zip(paths,cs)],flush=True)
    out=dict(stats=st,paths=paths,compositions=cs);dump('g201_audit.json',out);return out
if __name__=='__main__':run()
