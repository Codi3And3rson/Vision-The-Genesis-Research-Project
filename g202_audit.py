"""Independent certificate replay, including composed finite-capacity witnesses."""
from g202_research import *

def replay(u,ref,ids,t,out):
    v=Universe.from_state(ref);w=component(u,set(ids));m={};unused=components(w)
    for a in components(v):
        x=component(v,a)
        for b in unused:
            mm=mapping(x,component(w,b))
            if mm is not None:m.update(mm);unused.remove(b);break
        else:raise AssertionError('component mapping missing')
    assert not unused and verify_mapping(v,w,m)
    for a,b in t:
        p=[m[a],m[b]];na,nb=v.next_id,u.next_id
        assert u.rewrite(*p)==v.rewrite(a,b);out.append(p);m.update(zip(range(na,v.next_id),range(nb,u.next_id)))
    m={a:m[a] for a in v.agents};ids=set(m.values());assert verify_mapping(v,component(u,ids),m)
    return ids

def check_normalized(z,r):
    u=ready(z['nodes'][r['root']]);t=r['trace'];pos=0;boundary=None
    for j,b in enumerate(r['batches']):
        if r['cycle'] and j==r['cycle']['round']:boundary=u.state()
        ps=u.active_pairs();assert [list(p) for p in ps]==t[pos:b['batch_end']]
        for p in ps:u.rewrite(*p);pos+=1
        # Any extra rewrite must belong to a component detached at batch end;
        # each touched component must disappear before the next batch.
        owners={a:i for i,c in enumerate(components(u)) for a in c};touched=set()
        if pos<b['end']:assert len(set(owners.values()))>1
        while pos<b['end']:
            a,c=t[pos];owner=owners[a];assert owner==owners[c];touched.add(owner);n=u.next_id;u.rewrite(a,c)
            for x in range(n,u.next_id):owners[x]=owner
            pos+=1
        assert not any(owners[a] in touched for a in u.agents)
    assert pos==len(t) and u.state()==r['final']
    if r['status']=='cycle':
        assert boundary==r['cycle']['boundary'] and canon(ready(boundary))==canon(u) and len(components(u))==1
        assert r['cycle']['start']==(r['batches'][r['cycle']['round']-1]['end'] if r['cycle']['round'] else 0)
        assert r['cycle']['turnover']==not_overlap(boundary,u)
    elif r['status']=='normal':assert u.agents and not u.active_pairs() and len(components(u))==1
    elif r['status']=='extinct':assert not u.agents
    elif r['status']=='split':assert len(components(u))>1
    return pos

def not_overlap(s,u):return not bool(set(a for a,_ in s['agents'])&set(u.agents))

def full_capacity(z,node):
    old=read('g201_capacity.json');old_comps=read('g201_audit.json')['compositions'];term={b['node']:b for b in old['terminals']};old_rows={r['start']:r for r in old['rows']};old_cs={r['start']:next(c for c in old_comps if c['path']==r['path']) for r in old['rows']}
    gidx={canon(ready(s)):i for i,s in enumerate(z['nodes'])};proof={int(i):p for i,p in z['capacity'].items()};u=ready(z['nodes'][node]);initial=u.state();out=[];tasks=[]
    def leaf(ref,ids,prefix,period):
        ids=replay(u,ref,ids,prefix,out)
        if ids:tasks.append((component(u,ids).state(),ids,period))
        return ids
    def side(b,ids):
        s=b['screen'];ids=replay(u,s['initial'],ids,s['trace'],out)
        if b['status']=='extinct':assert not ids;return
        if b['status']=='nonempty_normal':assert len(components(component(u,ids)))==1 and not component(u,ids).active_pairs();tasks.append((component(u,ids).state(),ids,[]));return
        assert b['status']=='renewing';r=b['recurrence'];tasks.append((r['initial'],ids,r['trace']))
    def visit(i,ids,stack):
        assert i not in stack;stack=stack|{i};p=proof[i];k=p['kind']
        if k=='side_certificate':side(z['certs'][p['cert']],ids)
        elif k=='normalized_terminal':
            b=z['normalized'][p['record']];r=b['cycle'];t=b['trace']
            if r:
                ids=replay(u,z['nodes'][i],ids,t[:r['start']],out);tasks.append((r['boundary'],ids,t[r['start']:]))
            else:
                ids=replay(u,z['nodes'][i],ids,t,out)
                if ids:assert not component(u,ids).active_pairs();tasks.append((component(u,ids).state(),ids,[]))
        elif k=='inherited_terminal':
            b=term[i];ids=replay(u,b['initial'],ids,b['prefix'],out)
            if ids:tasks.append((b['boundary'],ids,b['period']))
        elif k=='inherited_capacity':
            c=old_cs[i];b=old_rows[i];ids=replay(u,c['initial'],ids,c['trace'],out);ids=replay(u,b['initial'],ids,b['trace'][:b['prefix_steps']],out);tasks.append((b['boundary'],ids,b['trace'][b['prefix_steps']:]))
        else:
            assert k=='edge';e=z['edges'][p['edge']];v=Universe.from_state(e['initial']);m=mapping(v,component(u,ids));assert m
            for a,b in e['trace']:
                na,nb=v.next_id,u.next_id;pair=[m[a],m[b]];assert u.rewrite(*pair)==v.rewrite(a,b);out.append(pair);m.update(zip(range(na,v.next_id),range(nb,u.next_id)))
            assert v.state()==e['final'];visit(e['target'],{m[a] for a in e['child_ids']},stack)
            for s in e['side']:
                b=z['certs'][s['cert']];ids={m[a] for a in s['ids']}
                if b['status']=='unresolved':visit(gidx[canon(ready(b['initial']))],ids,stack)
                else:side(b,ids)
    visit(node,set(u.agents),set());boundary=u.state();prefix=len(out);assert len(components(u))==proof[node]['capacity'];assert set().union(*(ids for _,ids,_ in tasks))==set(u.agents)
    for ref,ids,t in tasks:
        oldkey=canon(component(u,ids));newids=replay(u,ref,ids,t,out);assert canon(component(u,newids))==oldkey
    assert canon(u)==canon(ready(boundary)) and len(components(u))==proof[node]['capacity']
    return dict(node=node,capacity=proof[node]['capacity'],initial=initial,trace=out,prefix=prefix,boundary=boundary,final=u.state(),period=len(out)-prefix)

def run():
    z=read('g202_evidence.json');old=read('g201_evidence.json');st=Counter();assert z['edges'][:z['initial_edges']]==old['edges'];assert z['nodes'][:z['initial_nodes']]==old['nodes']
    for e in z['edges'][z['initial_edges']:]:
        u=Universe.from_state(e['initial']);assert mapping(ready(z['nodes'][e['source']]),u)
        for p in e['trace']:u.rewrite(*p);st['edge_steps']+=1
        assert u.state()==e['final'];cs=components(u);ids=set(e['child_ids']);assert ids in cs and mapping(ready(z['nodes'][e['target']]),component(u,ids));assert {frozenset(c) for c in cs if c!=ids}=={frozenset(s['ids']) for s in e['side']};st['edges']+=1
        for s in e['side']:assert mapping(ready(z['certs'][s['cert']]['initial']),component(u,set(s['ids'])))
    for r in z['normalized']:st['normalized_steps']+=check_normalized(z,r);st['normalized']+=1
    for b in z['certs'][z['initial_certs']:]:
        # No new side certificate is accepted without native replay.
        s=b['screen'];u=Universe.from_state(s['initial']);pos=0
        for _ in range(s['rounds']):
            ps=u.active_pairs();assert [list(p) for p in ps]==s['trace'][pos:pos+len(ps)]
            for p in ps:u.rewrite(*p);pos+=1
        assert pos==len(s['trace']) and u.state()==s['final'];st['side_steps']+=pos;st['side_certs']+=1
        if b['status']=='extinct':assert not u.agents
        elif b['status']=='nonempty_normal':assert len(components(u))==1 and not u.active_pairs()
        elif b['status']=='renewing':
            r=b['recurrence'];v=Universe.from_state(r['initial']);assert mapping(u,v);pos=0
            for end in r['rounds']:
                ps=v.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:end]
                for p in ps:v.rewrite(*p);assert len(components(v))==1
                pos=end
            assert v.state()==r['final'] and mapping(u,v) and not_overlap(r['initial'],v);st['side_steps']+=pos
    assert graph_metrics(len(z['nodes']),z['edges'])==z['final'];rows=[]
    for i in sorted(map(int,z['capacity'])):
        r=full_capacity(z,i);rows.append(r);st['capacity_steps']+=len(r['trace']);st['capacity_witnesses']+=1
    out=dict(stats=dict(st),capacities=rows);dump('g202_audit.json',out);print(st,flush=True);return out
if __name__=='__main__':run()
