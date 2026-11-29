"""G-201: native component-graph expansion and bounded connectors."""
from g200_research import *
PERSIST={'renewing','nonempty_normal'}
def dump(fn,z):
    open(fn,'w').write(json.dumps(z,separators=(',',':'))+'\n')
class Graph:
    def __init__(self):
        self.nodes=[];self.index={};self.edges=[];self.bank={};self.certs=[]
    def intern(self,u):
        k=canon(u);assert len(k)==1
        if k not in self.index:
            self.index[k]=len(self.nodes);self.nodes.append(ready(u.state()).state())
        return self.index[k]
    def cert(self,u):
        k=canon(u)
        if k not in self.bank:
            self.bank[k]=len(self.certs);self.certs.append(classify(u.state()))
        return self.bank[k]
    def add(self,source,trace,u,ids,label,known=False,ref=None):
        ids=set(ids);cs=components(u);assert ids in cs;child=self.intern(component(u,ids));sides=[]
        for c in cs:
            if c==ids:continue
            b=self.cert(component(u,c));sides.append(dict(ids=sorted(c),cert=b,status=self.certs[b]['status']))
        if known:assert any(x['status'] in PERSIST for x in sides)
        self.edges.append(dict(source=source,target=child,initial=ref if ref is not None else self.nodes[source],trace=trace,final=u.state(),child_ids=sorted(ids),side=sides,label=label));return child

def inherited(g):
    rows=[]
    for z in read('g197_evidence.json')['rows']:
        c=z['case'];rows.append(('G196',c['profile'],c['step'],c['parent'],c['A'],c['split_trace'],c['split_state']))
    for src,fn,sfn in [('G199','g199_audit.json','g199_screen.json'),('G200','g200_audit.json','g200_redesign.json')]:
        screen=read(sfn)['rows']
        for c in read(fn)['shared']:rows.append((src,c['index'],c['step'],c['P'],c['A'],screen[c['index']]['trace'][:c['step']],c['initial']))
    for src,i,step,P,A,t,s in rows:g.intern(ready(P));g.intern(ready(A))
    old=read('g200_lineage.json');assert len(g.nodes)==old['nodes']==119
    for i,(src,j,step,P,A,t,s) in enumerate(rows):
        u=Universe.from_state(P)
        for p in t:u.rewrite(*p)
        assert u.state()==s
        a=next(c for c in components(u) if mapping(ready(A),component(u,c)))
        child=g.add(g.intern(ready(P)),t,u,a,f'{src}:{j}:{step}',True,P)
        assert (g.edges[-1]['source'],child)==(old['arcs'][i]['parent'],old['arcs'][i]['child'])
    return sorted({e['target'] for e in g.edges}),sorted({e['source'] for e in g.edges})

def segment(g,root,roundcap=20,popcap=160):
    u=Universe.from_state(g.nodes[root]);t=[];rounds=0;status='round_cap';known=set(g.index);matches=[];new=[]
    for r in range(roundcap):
        ps=u.active_pairs()
        if not ps:status='normal' if u.agents else 'extinct';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        rounds+=1
        for p in ps:
            u.rewrite(*p);t.append(list(p));cs=components(u)
            if len(cs)!=1:
                status='split' if cs else 'extinct'
                for ids in cs:
                    b=g.cert(component(u,ids));j=g.add(root,t.copy(),u,ids,'expansion_split');new.append((j,g.certs[b]['status']))
                return dict(root=root,status=status,trace=t,final=u.state(),rounds=rounds,new=new,matches=matches)
            if len(u.agents)<=48 and canon(u) in known:
                j=g.add(root,t.copy(),u,cs[0],'expansion_connector');matches.append(j)
                return dict(root=root,status='known_match',trace=t,final=u.state(),rounds=rounds,new=new,matches=matches)
    if len(components(u))==1 and t:
        j=g.add(root,t,u,set(u.agents),'expansion_boundary');new.append((j,'unresolved' if status.endswith('cap') else status))
    return dict(root=root,status=status,trace=t,final=u.state(),rounds=rounds,new=new,matches=matches)

def connectors(g,root,targets,depth=8,cap=200):
    s=g.nodes[root];u=Universe.from_state(s);targetkeys={canon(ready(g.nodes[i])):i for i in targets};target_sizes={len(g.nodes[i]['agents']) for i in targets};seen={canon(u)};todo=deque([(s,[])]);hits={};st=Counter()
    while todo:
        s,t=todo.popleft();u=Universe.from_state(s);st['expanded']+=1
        if len(t)==depth:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);v.rewrite(*p);st['trials']+=1;tt=t+[list(p)];cs=components(v)
            if len(cs)!=1:st['split_skipped']+=1;continue
            if min(abs(len(v.agents)-n) for n in target_sizes)>2*(depth-len(tt)):st['size_pruned']+=1;continue
            k=canon(v)
            if k in targetkeys and targetkeys[k]!=root and targetkeys[k] not in hits:
                j=g.add(root,tt,v,cs[0],'bounded_connector');hits[j]=len(g.edges)-1
            if k in seen:continue
            if len(seen)>=cap:st['omitted']+=1;continue
            seen.add(k);todo.append((v.state(),tt))
    return dict(root=root,depth=depth,cap=cap,states=len(seen),stats=dict(st),hits=hits,status='capped' if st['omitted'] else 'closed')

def graph_metrics(n,edges):
    adj=[[] for _ in range(n)]
    for i,e in enumerate(edges):adj[e['source']].append((e['target'],i))
    reach=[]
    for a in range(n):
        todo=[a];seen={a}
        while todo:
            for b,_ in adj[todo.pop()]:
                if b not in seen:seen.add(b);todo.append(b)
        reach.append(seen)
    productive=[i for i,e in enumerate(edges) if any(s['status'] in PERSIST for s in e['side'])]
    cyclic=[i for i in productive if edges[i]['source'] in reach[edges[i]['target']]]
    remaining=set(range(n));scc=[]
    while remaining:
        a=min(remaining);c={b for b in reach[a] if a in reach[b]};remaining-=c;scc.append(c)
    return dict(nodes=n,edges=len(edges),unique_arcs=len({(e['source'],e['target']) for e in edges}),productive_edges=len(productive),productive_cycle_edges=cyclic,sccs=len(scc),cyclic_sccs=sum(len(c)>1 or any(b==a for a in c for b,_ in adj[a]) for c in scc),max_scc=max(map(len,scc),default=0),reachable_pairs=sum(len(r)-1 for r in reach),productive_composable_vertices=len({edges[i]['target'] for i in productive}&{edges[i]['source'] for i in productive}))

def run():
    g=Graph();children,parents=inherited(g);initial=graph_metrics(len(g.nodes),g.edges);print('inherited',initial,flush=True)
    todo=deque((i,0) for i in children);scheduled=set(children);segments=[]
    while todo and len(segments)<120:
        i,d=todo.popleft();r=segment(g,i);r['generation']=d;segments.append(r)
        for j,st in r['new']:
            if st=='unresolved' and d<2 and j not in scheduled:scheduled.add(j);todo.append((j,d+1))
        if len(segments)%20==0:print('segment',len(segments),len(g.nodes),len(g.edges),flush=True)
    after=graph_metrics(len(g.nodes),g.edges);print('expansion',Counter(r['status'] for r in segments),after,flush=True)
    rows=[]
    for i in children:
        rows.append(connectors(g,i,parents+children))
        if len(rows)%10==0:print('connectors',len(rows),flush=True)
    z=dict(nodes=g.nodes,edges=g.edges,certs=g.certs,roots=children,parents=parents,segments=segments,unexpanded_queue=list(todo),connectors=rows,initial=initial,after_expansion=after,final=graph_metrics(len(g.nodes),g.edges))
    dump('g201_evidence.json',z);print('final',z['final'],flush=True);return z
if __name__=='__main__':run()
