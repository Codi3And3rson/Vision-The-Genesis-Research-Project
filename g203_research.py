"""G-203: indexed local motifs, matched redesign, native productive graph expansion."""
from g202_research import *
from genesis_kernel import ARITY
from itertools import combinations

def load202():
    z=read('g202_evidence.json');g=Graph();g.nodes=list(z['nodes']);g.edges=list(z['edges']);g.certs=list(z['certs']);g.index={canon(ready(s)):i for i,s in enumerate(g.nodes)};g.bank={canon(ready(b['initial'])):i for i,b in enumerate(g.certs)};return g,z

def local(u,a,r):
    # Ordered rooted radius-r ball; outside endpoints record species/port, not aliasing.
    order=[a];dist={a:0};idx={a:0}
    for x in order:
        if dist[x]==r:continue
        for p in range(ARITY[u.agents[x]]+1):
            y=u.wires.get((x,p))
            if y and y[0] not in idx:idx[y[0]]=len(order);dist[y[0]]=dist[x]+1;order.append(y[0])
    rows=[]
    for x in order:
        row=[u.agents[x]]
        for p in range(ARITY[u.agents[x]]+1):
            y=u.wires.get((x,p))
            row.append(('free',) if y is None else ('in',idx[y[0]],y[1]) if y[0] in idx else ('out',u.agents[y[0]],y[1]))
        rows.append(tuple(row))
    return tuple(rows)

def hist(u,r):return Counter(local(u,a,r) for a in u.agents)
def snap(u):
    return dict(pop=len(u.agents),active=len(u.active_pairs()),components=len(components(u)),r2={repr(k):v for k,v in sorted(hist(u,2).items())})

def growth(g,i,roundcap=16,popcap=256):
    u=ready(g.nodes[i]);initial=u.state();t=[];rounds=[];snaps=[snap(u)];status='round_cap';seen=set();samples=[]
    for r in range(roundcap):
        ps=u.active_pairs()
        if not ps:status='normal' if u.agents else 'extinct';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        if len(u.agents)<=40:
            k=canon(u)
            if k in seen:status='cycle';break
            seen.add(k)
        for p in ps:u.rewrite(*p);t.append(list(p))
        rounds.append(len(t));snaps.append(snap(u))
        if len(components(u))==1 and 8<=len(u.agents)<=40 and u.active_pairs():samples.append(u.state())
    runs=[]
    for j in range(3,len(snaps)):
        ss=snaps[j-3:j+1]
        if not all(x['components']==1 for x in ss) or not all(a['pop']<b['pop'] for a,b in zip(ss,ss[1:])):continue
        for k in sorted(ss[-1]['r2']):
            vs=[x['r2'].get(k,0) for x in ss]
            if all(a<b for a,b in zip(vs,vs[1:])):runs.append(dict(round=j,motif=k,counts=vs,pop=[x['pop'] for x in ss]))
    return dict(root=i,initial=initial,trace=t,rounds=rounds,snapshots=snaps,status=status,final=u.state(),runs=runs,samples=samples)

def option_pairs(P,seen,rng,per=3):
    es=edges(P);active=set(P.active_pairs());opts=list(combinations(es,2));rng.shuffle(opts);h={a:local(P,a,0) for a in P.agents};groups={'motif_preserved':[],'motif_changed':[]};local_seen=set(seen)
    for e,f in opts:
        if len(set(a for a,p in e+f))!=4:continue
        for flip in (0,1):
            v=switch(P,e,f,flip)
            if set(v.active_pairs())!=active or len(components(v))!=1:continue
            same=all(local(v,a,0)==h[a] for a in {a for a,p in e+f});group='motif_preserved' if same else 'motif_changed'
            if len(groups[group])>=per:continue
            k=canon(v)
            if k in local_seen:continue
            local_seen.add(k);groups[group].append((v,[e,f,flip]))
        if all(len(x)==per for x in groups.values()):return groups
    return None

def run():
    g,z=load202();initial_nodes=len(g.nodes);initial_edges=len(g.edges);initial_certs=len(g.certs);oldproof=capacities(g,z['normalized']);assert len(oldproof)==42
    roots=[i for i in z['roots'] if i not in oldproof];rows=[growth(g,i) for i in roots];print('growth',len(rows),Counter(r['status'] for r in rows),'runs',sum(len(r['runs']) for r in rows),flush=True)
    rng=random.Random(203001);seen=set(g.index);variants=[];selected=[];bank={};cache={}
    for r in sorted(rows,key=lambda r:(not bool(r['runs']),r['root'])):
        for s in r['samples'][:5]:
            P=ready(s);gs=option_pairs(P,seen,rng)
            if gs is None:continue
            source=len(selected);selected.append(dict(root=r['root'],state=P.state(),has_growth_run=bool(r['runs'])))
            for group,ls in gs.items():
                for v,change in ls:
                    seen.add(canon(v));p=profile6(v,12,128);p.update(source=source,group=group,change=change)
                    for sp in p['splits']:
                        sp['branches']=[]
                        for child in sp['children']:
                            k=canon(ready(child))
                            if k not in bank:bank[k]=dict(index=len(bank),**classify(child))
                            sp['branches'].append(bank[k]['index'])
                    variants.append(p)
            break
        if len(selected)>=12:break
    print('redesign',len(selected),len(variants),len(bank),flush=True)
    norm=list(z['normalized']);extra=[];todo=deque((i,d) for i,d in z['queue'] if i not in oldproof);scheduled={i for i,d in todo};skip=[];bs=list(bank.values())
    for r in variants:
        if not r['splits']:continue
        P=ready(r['initial']);u=Universe.from_state(r['initial']);by={s['step']:s for s in r['splits']}
        for j,p in enumerate(r['trace'],1):
            u.rewrite(*p)
            if j not in by or len(components(u))!=2:continue
            if not any(bs[b]['status'] in PERSIST for b in by[j]['branches']):continue
            i=g.intern(P)
            for c in components(u):
                b=g.cert(component(u,c))
                if g.certs[b]['status']=='unresolved':
                    x=g.add(i,r['trace'][:j],u,c,'g203_motif_productive',True,r['initial'])
                    if x not in scheduled and x not in oldproof:scheduled.add(x);todo.append((x,0))
    while todo and len(extra)<36:
        i,d=todo.popleft();current=capacities(g,norm)
        if i in current:skip.append(i);continue
        r=normalized(g,i,len(norm),cache,24,256);r['generation']=d;norm.append(r);extra.append(r)
        for j in r['children']:
            if j not in scheduled and d<3:scheduled.add(j);todo.append((j,d+1))
    final=capacities(g,norm)
    out=dict(nodes=g.nodes,edges=g.edges,certs=g.certs,parents=z['parents'],roots=z['roots'],initial_nodes=initial_nodes,initial_edges=initial_edges,initial_certs=initial_certs,initial_normalized=len(z['normalized']),normalized=norm,capacity=final,initial_capacity=oldproof,growth=rows,selected=selected,variants=variants,branches=bs,queue=list(todo),skipped=skip,final=graph_metrics(len(g.nodes),g.edges))
    dump('g203_evidence.json',out);print('final',out['final'],'capacity',len(final),'new normalized',len(extra),Counter(r['status'] for r in extra),flush=True);return out
if __name__=='__main__':run()
