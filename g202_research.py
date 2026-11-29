"""G-202: capacity propagation, fair waste-normalized trunks, adaptive connectors."""
from g201_audit import *
from heapq import heappush,heappop

def load_graph():
    z=read('g201_evidence.json');g=Graph();g.nodes=list(z['nodes']);g.edges=list(z['edges']);g.certs=list(z['certs']);g.index={canon(ready(s)):i for i,s in enumerate(g.nodes)};g.bank={canon(ready(b['initial'])):i for i,b in enumerate(g.certs)};return g,z

def capacities(g,terminals):
    """Finite proof DAG: each edge accounts for ALL detached components."""
    proofs={};side_nodes=[g.index.get(canon(ready(b['initial']))) for b in g.certs]
    def admit(i,n,why):
        if i in proofs:
            assert proofs[i]['capacity']==n,(i,n,proofs[i],why)
            return False
        proofs[i]=dict(capacity=n,**why);return True
    for i,b in enumerate(g.certs):
        j=side_nodes[i]
        if j is not None and b['status']!='unresolved':admit(j,int(b['status']!='extinct'),dict(kind='side_certificate',cert=i))
    for b in terminals:
        if b['status'] in ('extinct','normal','cycle'):
            admit(b['root'],int(b['status']!='extinct'),dict(kind='normalized_terminal',record=b['id']))
    for b in read('g201_capacity.json')['terminals']:
        admit(b['node'],int(b['status']!='extinct'),dict(kind='inherited_terminal',node=b['node']))
    for r in read('g201_capacity.json')['rows']:
        admit(r['start'],r['capacity'],dict(kind='inherited_capacity',start=r['start']))
    changed=True
    while changed:
        changed=False
        for i,e in enumerate(g.edges):
            if e['target'] not in proofs:continue
            n=proofs[e['target']]['capacity'];deps=[e['target']];ok=True
            for s in e['side']:
                b=g.certs[s['cert']];j=side_nodes[s['cert']]
                if b['status']!='unresolved':n+=int(b['status']!='extinct')
                elif j in proofs:n+=proofs[j]['capacity'];deps.append(j)
                else:ok=False;break
            if ok:changed|=admit(e['source'],n,dict(kind='edge',edge=i,dependencies=deps))
    return proofs

def erase_detached(u,t,cache,st):
    if len(components(u))>1:contract(u,t,st,cache)

def normalized(g,root,recid,cache,roundcap=24,popcap=192):
    u=ready(g.nodes[root]);t=[];batches=[];hist={};known=set(g.index);st=Counter();status='round_cap';cycle=None;children=[]
    for r in range(roundcap+1):
        cs=components(u)
        if not cs:status='extinct';break
        if len(cs)>1:
            status='split'
            for ids in cs:children.append(g.add(root,t.copy(),u,ids,'g202_normalized_split'))
            break
        k=canon(u)
        if k in hist:
            a,s,b=hist[k];status='cycle';cycle=dict(start=a,round=b,boundary=s,turnover=not bool(set(x for x,_ in s['agents'])&set(u.agents)));break
        hist[k]=(len(t),u.state(),len(batches))
        if t and k in known:
            status='known_match';children.append(g.add(root,t.copy(),u,cs[0],'g202_normalized_match'));break
        ps=u.active_pairs()
        if not ps:status='normal';break
        if r==roundcap:break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        for p in ps:u.rewrite(*p);t.append(list(p))
        mid=len(t);erase_detached(u,t,cache,st);batches.append(dict(batch_end=mid,end=len(t)))
    if status in ('round_cap','population_cap') and t and len(components(u))==1:
        children.append(g.add(root,t.copy(),u,set(u.agents),'g202_normalized_boundary'))
    return dict(id=recid,root=root,status=status,trace=t,batches=batches,final=u.state(),cycle=cycle,children=children,stats=dict(st))

def waste_connect(g,root,targets,depth,cap,cache):
    """Restricted Dijkstra: eager certified waste removal; other splits omitted."""
    u=ready(g.nodes[root]);targetkeys={canon(ready(g.nodes[i])):i for i in targets if i!=root};sizes={len(g.nodes[i]['agents']) for i in targets if i!=root};k=canon(u);best={k:0};heap=[(0,0,u.state(),[])];serial=0;st=Counter();hits={}
    while heap:
        cost,_,s,t=heappop(heap);u=Universe.from_state(s);key=canon(u)
        if best[key]!=cost:continue
        st['expanded']+=1
        if cost>=depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);st['trials']+=1;tt=t+[list(p)];erase_detached(v,tt,cache,st);c=len(tt)
            if len(components(v))!=1:st['split_or_extinct']+=1;continue
            if c>depth:st['depth_pruned']+=1;continue
            if not sizes or min(abs(len(v.agents)-n) for n in sizes)>2*(depth-c):st['size_pruned']+=1;continue
            k=canon(v)
            if k in targetkeys and targetkeys[k] not in hits:
                j=g.add(root,tt,v,set(v.agents),'g202_waste_connector');hits[j]=len(g.edges)-1
            if c>=best.get(k,10**9):continue
            if k not in best and len(best)>=cap:st['omitted']+=1;continue
            best[k]=c;serial+=1;heappush(heap,(c,serial,v.state(),tt))
    return dict(root=root,depth=depth,cap=cap,states=len(best),stats=dict(st),hits=hits,status='capped' if st['omitted'] else 'closed')

def run():
    g,z=load_graph();start=capacities(g,[]);print('capacity initial',len(start),Counter(x['capacity'] for x in start.values()),flush=True)
    cache={};rows=[];todo=deque((i,0) for i in z['roots'] if i not in start);seen={i for i,d in todo}
    while todo and len(rows)<75:
        i,d=todo.popleft();r=normalized(g,i,len(rows),cache);r['generation']=d;rows.append(r)
        for j in r['children']:
            if j not in seen and j not in start and d<2:
                seen.add(j);todo.append((j,d+1))
        if len(rows)%10==0:print('normalized',len(rows),len(g.nodes),Counter(x['status'] for x in rows),flush=True)
    middle=capacities(g,rows);print('capacity middle',len(middle),Counter(x['capacity'] for x in middle.values()),flush=True)
    targets=sorted(set(z['parents']+z['roots']+[e['source'] for e in g.edges if any(s['status'] in PERSIST for s in e['side'])])-set(middle));search=[];skipped=[]
    for r in z['connectors']:
        if r['status']!='capped':continue
        i=r['root']
        if i in middle:skipped.append(i);continue
        search.append(waste_connect(g,i,targets,10,280,cache))
        print('connector',i,search[-1]['status'],search[-1]['states'],len(search[-1]['hits']),flush=True)
    final=capacities(g,rows);metrics=graph_metrics(len(g.nodes),g.edges)
    out=dict(nodes=g.nodes,edges=g.edges,certs=g.certs,parents=z['parents'],roots=z['roots'],segments=z['segments'],initial_edges=len(z['edges']),initial_nodes=len(z['nodes']),initial_certs=len(z['certs']),initial_capacity=start,mid_capacity=middle,capacity=final,normalized=rows,queue=list(todo),connectors=search,skipped=skipped,targets=targets,final=metrics)
    dump('g202_evidence.json',out);print('final',metrics,'capacity',Counter(x['capacity'] for x in final.values()),flush=True);return out
if __name__=='__main__':run()
