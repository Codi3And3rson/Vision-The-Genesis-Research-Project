"""Exact wire-path defect oracle and bounded causal ideal search (closed binary nets)."""
from g169_ideal import *

class Paths:
    def __init__(self,R,h):
        self.h=h;self.initial_phi=phi(R);self.initial_n=len(R.agents)
        species=dict(R.agents);birth={a:0 for a in species};graph=collections.defaultdict(list)
        def link(a,b,m):graph[a].append((b,m));graph[b].append((a,m))
        for a,b in wires(R):link(a,b,0)
        for i,e in enumerate(h.events):
            a,b=e['pair'];r=e['rule'];m=1<<i
            if r==0:
                if species[a]=='delta':a,b=b,a
                p,q,t,s=e['born'];species.update({p:'delta',q:'delta',t:'gamma',s:'gamma'});birth.update({x:m for x in e['born']})
                for x,y in zip([(a,1),(a,2),(b,1),(b,2)],[(p,0),(q,0),(t,0),(s,0)]):link(x,y,m)
                for x,y in [((p,1),(t,1)),((p,2),(s,1)),((q,1),(t,2)),((q,2),(s,2))]:link(x,y,m)
            else:
                for j in (1,2):link((a,j),(b,3-j if r==1 else j),m)
        self.species=species;self.birth=birth;self.graph=graph
        assert all(len(v)<=2 for v in graph.values())
        dead={a:1<<i for a,i in h.consumer.items()};self.dead=dead
        def c(p):return int((species[p[0]]=='gamma')==(p[1]==0))
        terms=collections.Counter();self.wire_terms=[]
        for start in graph:
            for nxt,m in graph[start]:
                req=birth[start[0]]|m;forbid=dead.get(start[0],0);prev=start;at=nxt;seen={start}
                while at not in seen and not req&forbid:
                    seen.add(at);rb=req|birth[at[0]];fb=forbid|dead.get(at[0],0)
                    if start<at and not rb&fb:
                        self.wire_terms.append((start,at,rb,fb))
                        if c(start)==c(at):terms[rb,fb]+=1
                    opts=[(p,x) for p,x in graph[at] if p!=prev]
                    if not opts:break
                    assert len(opts)==1
                    prev,(at,m)=at,opts[0];req|=m
        self.terms=[(r,f,n) for (r,f),n in terms.items()]
    def potential(self,m):
        a,b,c=self.h.counts(m);n2=self.initial_n//2+a-b-c
        return n2+2*sum(n for r,f,n in self.terms if m&r==r and not m&f)
    def defect(self,m):
        d=m.bit_count()+self.initial_phi-self.potential(m);assert d>=0 and d%4==0
        return d//4
    def topology(self,m):
        agents={a:s for a,s in self.species.items() if m&self.birth[a]==self.birth[a] and not m&self.dead.get(a,0)}
        edges=[(a,b) for a,b,r,f in self.wire_terms if m&r==r and not m&f]
        assert len(edges)*2==3*len(agents)
        return agents,set(edges)

def search(R,P,K,cap=25000):
    q=quota(R,P,K);h,b=quota_wave(R,q);o=Paths(R,h);B=len(blocks(P));target=canon(P);bm=born_masks(h);stats=collections.Counter();complete=True;witness=None
    memo={};cover_seen=set();extension_seen=set()
    def info(m):
        if m in memo:return memo[m]
        c=h.counts(m);left=tuple(a-b for a,b in zip(q,c));n=sum(left);k=o.defect(m)
        live=sum(not m&x for x in h.hits)+sum(bool(m&x) and not m&y for x,y in bm)
        reason=None
        if k>K or K-k>2*(left[1]+left[2]):reason='defect_pruned'
        elif live+left[0]-2*n+(K-k+1)//2>B:reason='motif_pruned'
        memo[m]=(left,k,live,reason);stats['oracle_calls']+=1
        return memo[m]
    def ext(m):
        nonlocal complete,witness
        if not complete or witness:return
        if m in extension_seen:stats['extension_memo']+=1;return
        if len(extension_seen)>=cap:complete=False;stats['extension_cap']+=1;return
        extension_seen.add(m);stats['extension_nodes']+=1
        left,k,live,reason=info(m)
        if reason:stats['ext_'+reason]+=1;return
        if not sum(left):
            stats['ledger_endpoints']+=1;u,tr,ids=h.replay(R,m);assert o.potential(m)==phi(u) and k==K
            if len(blocks(u))!=B:stats['actual_motif_rejected']+=1;return
            stats['topology_checked']+=1
            if canon(u)==target:witness=dict(mask=m,trace=tr,final=u.state())
            return
        opts=[]
        for i,e in enumerate(h.events):
            if m>>i&1 or not left[e['rule']] or e['closure']&~m!=1<<i:continue
            nm=m|1<<i;li,dk,lv,why=info(nm)
            if why:stats['child_'+why]+=1;continue
            opts.append((lv,-dk,nm))
        for _,__,nm in sorted(opts):
            ext(nm)
            if not complete or witness:return
    def cover(m,skip):
        nonlocal complete
        if not complete or witness:return
        key=(m,skip)
        if key in cover_seen:stats['cover_memo']+=1;return
        if len(cover_seen)>=cap:complete=False;stats['cover_cap']+=1;return
        cover_seen.add(key);stats['cover_nodes']+=1
        left,k,live,reason=info(m)
        if reason:stats['cover_'+reason]+=1;return
        rem=[i for i,x in enumerate(h.hits) if not (m&x or skip>>i&1)]
        if not rem:stats['covers']+=1;ext(m);return
        if len(rem)-max(0,B-skip.bit_count())>2*sum(left):stats['cover_size_pruned']+=1;return
        choices=[]
        for i in rem:
            opts=set()
            for j in bits(h.hits[i]):
                nm=m|h.events[j]['closure']
                if all(a<=b for a,b in zip(h.counts(nm),q)):opts.add(nm)
            choices.append((len(opts),i,opts))
        _,i,opts=min(choices,key=lambda x:(x[0],x[1]))
        for nm in sorted(opts,key=lambda n:(n.bit_count(),n)):
            cover(nm,skip)
            if not complete or witness:return
        if skip.bit_count()<B:cover(m,skip|1<<i)
    cover(0,0)
    return dict(K=K,q=q,events=len(h.events),waves=len(h.ends),blocked=b,path_terms=len(o.wire_terms),potential_terms=len(o.terms),cap=cap,complete=complete,stats=dict(stats),witness=witness)

if __name__=='__main__':
    import sys
    rows=[];cap=int(sys.argv[1]) if len(sys.argv)>1 else 25000
    for r in load('g168_repair.json')['rows']:
        for K in (1,2,3,4):
            z=search(clone(r['remainder']),clone(r['root']),K,cap);z['label']=r['label'];rows.append(z);print(z['label'],K,z['complete'],z['stats'],flush=True);save('g170_frontiers.json',dict(rows=rows))
