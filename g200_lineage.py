"""Exact topology graph of observed persistent-sibling transitions.
Edges are certified finite native histories restricted to an unresolved child;
other previously separated components are not deleted. Each edge has a
nonvanishing sibling. Cycles would imply a productive return by composition.
"""
from g200_research import *

def graph_audit():
    rows=[];ids={};arcs=[]
    def idx(s):
        k=canon(ready(s))
        if k not in ids:ids[k]=len(ids)
        return ids[k]
    for z in read('g197_evidence.json')['rows']:
        c=z['case'];rows.append(('G196',c['profile'],c['step'],c['parent'],c['A']))
    for source,fn in [('G199','g199_audit.json'),('G200','g200_audit.json')]:
        for c in read(fn)['shared']:rows.append((source,c['index'],c['step'],c['P'],c['A']))
    for src,i,step,P,A in rows:arcs.append(dict(source=src,index=i,step=step,parent=idx(P),child=idx(A)))
    adj={i:set() for i in ids.values()}
    for x in arcs:adj[x['parent']].add(x['child'])
    # reachability on this finite observed graph only; no extrapolation.
    cycles=[];longest=0;reachable_pairs=0
    for a in adj:
        todo=[(b,1) for b in adj[a]];d={}
        while todo:
            b,n=todo.pop(0)
            if b in d:continue
            d[b]=n;todo.extend((c,n+1) for c in adj[b])
        if a in d:cycles.append(a)
        longest=max(longest,max(d.values(),default=0));reachable_pairs+=len(d)
    return dict(arcs=arcs,nodes=len(ids),unique_edges=sum(map(len,adj.values())),parent_nodes=len({x['parent'] for x in arcs}),child_nodes=len({x['child'] for x in arcs}),composable_nodes=len({x['parent'] for x in arcs}&{x['child'] for x in arcs}),cycle_nodes=cycles,max_shortest_distance=longest,reachable_pairs=reachable_pairs)
if __name__=='__main__':
    z=graph_audit();open('g200_lineage.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print({k:v for k,v in z.items() if k!='arcs'})
