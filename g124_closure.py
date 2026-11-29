"""Reachability in a finite population window, with exact marked-wire return search."""
from g124_routes import *
from collections import deque,defaultdict
from g114_return import correspondence,free

def closure(initial,cap,limit):
    u=clone(initial);nodes=[u];keys={canon(u):0};arcs=[];adj=defaultdict(list);c=Counter();i=0
    while i<len(nodes) and i<limit:
        v=nodes[i]
        for p in v.active_pairs():
            w=clone(v);rule=w.rewrite(*p);c['options']+=1
            if len(w.agents)>cap or passive(w)[0] or free(w)!=free(u):c['excluded']+=1;continue
            k=canon(w)
            if k not in keys:
                if len(nodes)>=limit:c['node_cut']+=1;continue
                keys[k]=len(nodes);nodes.append(w)
            j=keys[k];m=correspondence(w,nodes[j]);assert m is not None;z=len(arcs);arcs.append((i,j,p,m));adj[i].append(z)
        i+=1
    c['nodes']=len(nodes);c['edges']=len(arcs);c['expanded']=i
    g=nx.DiGraph();g.add_nodes_from(range(len(nodes)));g.add_edges_from((a,b) for a,b,_,_ in arcs);scc=list(nx.strongly_connected_components(g));ids={v:k for k,s in enumerate(scc) for v in s};c['sccs']=len(scc);c['cyclic_sccs']=sum(len(s)>1 or any(g.has_edge(x,x) for x in s) for s in scc)
    def remap(w,m):return tuple(sorted((m[a],i) for a,i in w))
    data={};starts=[];sadj=defaultdict(list)
    for k,(a,b,p,m) in enumerate(arcs):
        if ids[a]!=ids[b]:continue
        c['recurrent_edges']+=1;v=nodes[a];w,z=transition(v,p);data[k]=(z,m);sadj[a].append(k)
        if z['rule']!='gamma-delta':
            for e in z['outputs']:
                if oriented(w,e):starts.append((k,b,remap(e,m)));c['directed_starts']+=1
    # Track any newly directed annihilation output along every SCC-internal choice.
    # A return can exist only if some marked wire is consumed by a mixed event.
    todo=deque();prev={};hits=[]
    for k,b,e in starts:
        if (b,e) not in prev:prev[b,e]=(None,k);todo.append((b,e))
    while todo:
        s,e=todo.popleft();c['product_states']+=1
        for k in sadj[s]:
            z,m=data[k];a,b,p,_=arcs[k];c['product_edges']+=1
            if e==z['principal'] and z['rule']=='gamma-delta':
                path=[k];x=(s,e)
                while x is not None:
                    x,j=prev[x];path.append(j)
                path.reverse();hits.append(path);c['mixed_hits']+=1;continue
            f=z['routes'][e]
            if f is None:continue
            x=(b,remap(f,m))
            if x not in prev:prev[x]=((s,e),k);todo.append(x)
    witnesses=[]
    # Lift each hit to a closed native walk by appending any SCC return path.
    for path in hits[:8]:
        a=arcs[path[0]][0];b=arcs[path[-1]][1];tail=nx.shortest_path(g,b,a)
        for x,y in zip(tail,tail[1:]):path.append(next(k for k in adj[x] if arcs[k][1]==y))
        start=nodes[a];v=clone(start);m={x:x for x in start.agents};trace=[]
        for k in path:
            x,y,p,mp=arcs[k];q=tuple(sorted(m[i] for i in p));n=v.next_id;nv=nodes[x].next_id;v.rewrite(*q);trace.append(q);m.update(zip(range(nv,nv+v.next_id-n),range(n,v.next_id)));m={j:m[i] for i,j in mp.items()};assert verify_mapping(nodes[y],v,m)
        assert verify_mapping(start,v,m);z=analyse(start.state(),trace,m);assert z['ann_to_mixed'];fair=set(start.active_pairs())<=set(trace);c['witnesses']+=1;c['fair_witnesses']+=fair
        witnesses.append(dict(initial=start.state(),trace=trace,mapping=m,fair=fair,**z))
    return dict(status='node_limited' if c['node_cut'] else 'complete_window',cap=cap,stats=dict(c),witnesses=witnesses)

def experiment():
    data=read('g124_routes.json');prs=read('g122_lineage.json')['rows']+[extract(r['unrestricted_witness']) for r in read('g122_near.json')['rows'] if r.get('unrestricted')=='sat']+[r['plain']['witness'] for r in read('g123_search.json')['rows'] if 'plain' in r];sources={'g118':read('g118_survey.json')['rows'],'g120':read('g120_native.json')['rows']};roots=[];seen=set()
    def add(group,index,u):
        k=canon(u)
        if k in seen or passive(u)[0]:return
        seen.add(k);roots.append((group,index,u.state()))
    for i,r in enumerate(prs):
        if i<9 or i in [75,81,99,106] or i%7==0:add('periodic',i,clone(r['initial']))
    for group in sources:
        rs=[r for r in data['rows'] if r['group']==group and r['stats'].get('clean_ann_output_to_mixed')];rs.sort(key=lambda r:(len(sources[group][r['index']]['initial']['agents']),-r['stats']['clean_ann_output_to_mixed'],r['index']))
        n=0
        for r in rs:
            i=r['index'];s=sources[group][i];v=clone(s['initial']);j=min(a for a,b in r['directed_to_mixed'] if a<b);tr=s['path']['trace'];
            for p in tr[:j]:v.rewrite(*p)
            before=len(roots);add(group,i,v);n+=len(roots)-before
            if n>=24:break
    c=Counter();rows=[]
    for group,i,s in roots:
        cap=min(24,len(s['agents'])+4);r=closure(s,cap,144);c.update(r['stats']);c['roots']+=1;c[r['status']]+=1;rows.append(dict(group=group,index=i,initial=s,result=r));print(len(rows),group,i,r['status'],r['stats'],flush=True)
    return dict(stats=dict(c),rows=rows)
if __name__=='__main__':write('g124_closure.json',experiment())
