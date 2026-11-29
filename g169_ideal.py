"""Causal wire provenance and quota-constrained motif cover certificates.
Observer only; all states produced by the native kernel.
"""
from g168_repair import *

def edge(a,b):return tuple(sorted((a,b)))
def bits(x):
    while x:
        b=x&-x;yield b.bit_length()-1;x-=b

class History:
    def __init__(self,root):
        self.u=clone(root);self.u.capacity=20000;self.u.fuel=1000000
        self.support={e:0 for e in wires(self.u)};self.creator={a:0 for a in self.u.agents};self.events=[];self.consumer={};self.ends=[];self.initial=tuple(sorted(blocks(root)))
    def step(self,p,rank):
        u=self.u;a,b=p;idx=len(self.events);bit=1<<idx
        if u.agents[a]=='delta' and u.agents[b]=='gamma':a,b=b,a
        sp=u.agents[a];mixed=sp!=u.agents[b];rule=0 if mixed else 1 if sp=='gamma' else 2
        deps=self.support[edge((a,0),(b,0))]|self.creator[a]|self.creator[b]
        # Store transitive closure of activation dependencies (birth + principal wire path).
        closure=deps
        for i in bits(deps):closure|=self.events[i]['closure']
        closure|=bit
        aux=[(x,i) for x in (a,b) for i in (1,2)];old={edge(x,u.wires[x]) for x in aux};old.add(edge((a,0),(b,0)))
        n=u.next_id;born=tuple(range(n,n+4)) if mixed else ()
        graph=collections.defaultdict(list)
        def link(x,y,s):graph[x].append((y,s));graph[y].append((x,s))
        for x,y in old:
            if (a,0) in (x,y):continue
            link(x,y,self.support[x,y])
        if mixed:
            p0,q,r,s=born
            for x,y in zip(aux,[(p0,0),(q,0),(r,0),(s,0)]):link(x,y,0)
            for x,y in [((p0,1),(r,1)),((p0,2),(s,1)),((q,1),(r,2)),((q,2),(s,2))]:link(x,y,0)
        else:
            link((a,1),(b,2 if sp=='gamma' else 1),0);link((a,2),(b,1 if sp=='gamma' else 2),0)
        output={};seen=set()
        for x in graph:
            if x in seen:continue
            stack=[x];seen.add(x);ext=[];support=bit
            while stack:
                y=stack.pop()
                if y[0] not in (a,b):ext.append(y)
                for z,s in graph[y]:
                    support|=s
                    if z not in seen:seen.add(z);stack.append(z)
            assert len(ext) in (0,2)
            if ext:output[edge(*ext)]=support
        for e in old:del self.support[e]
        self.support.update(output)
        assert u.rewrite(a,b)==RULES[rule]
        assert all(u.wires[x]==y for x,y in output) and len(self.support)*2==len(u.wires)
        for x in (a,b):self.consumer[x]=idx;del self.creator[x]
        for x in born:self.creator[x]=bit
        self.events.append(dict(pair=tuple(sorted((a,b))),rule=rule,born=born,rank=rank,deps=deps,closure=closure))
    def wave(self,L,cap=2500):
        for rank in range(1,L+1):
            ps=self.u.active_pairs()
            if not ps:return 'normal'
            if len(self.u.agents)+2*sum(self.u.agents[a]!=self.u.agents[b] for a,b in ps)>cap:return 'cap'
            for p in ps:self.step(p,rank)
            self.ends.append(len(self.events))
        return 'horizon'
    def counts(self,mask):
        return tuple((mask&m).bit_count() for m in self.rule_masks)
    def prepare(self):
        self.rule_masks=tuple(sum(1<<i for i,e in enumerate(self.events) if e['rule']==r) for r in range(3))
        self.hits=[]
        for b in self.initial:self.hits.append(sum(1<<i for i in {self.consumer[a] for a in b if a in self.consumer}))
    def replay(self,root,mask):
        u=clone(root);u.capacity=20000;u.fuel=1000000;ids={a:a for a in u.agents};trace=[]
        for i in bits(mask):
            e=self.events[i];p=tuple(ids[a] for a in e['pair']);assert p in u.active_pairs() or p[::-1] in u.active_pairs()
            n=u.next_id;assert u.rewrite(*p)==RULES[e['rule']];trace.append(p)
            ids.update(zip(e['born'],range(n,u.next_id)))
        return u,trace,ids

def inspect():
    for r in load('g168_repair.json')['rows']:
        R=clone(r['remainder']);P=clone(r['root']);h=History(R);stop=h.wave(13);h.prepare()
        print(r['label'],stop,len(h.events),len(h.ends),len(h.u.agents),'initial consumed',sum(a in h.consumer for b in h.initial for a in b),flush=True)
        for K in (1,2):
            q=quota(R,P,K);feas=[i for i,e in enumerate(h.events) if all(a<=b for a,b in zip(h.counts(e['closure']),q))]
            f=sum(1<<i for i in feas);print(K,q,len(feas),'coverable',sum(bool(m&f) for m in h.hits),'options',[ (m&f).bit_count() for m in h.hits],flush=True)

def required(h,p):
    a,b=p;deps=h.support[edge((a,0),(b,0))]|h.creator[a]|h.creator[b];out=deps
    for i in bits(deps):out|=h.events[i]['closure']
    return out

def rule_of(u,p):
    a,b=(u.agents[x] for x in p);return 0 if a!=b else 1 if a=='gamma' else 2

def quota_wave(root,q):
    h=History(root);h.rule_masks=(0,0,0);blocked=0
    for rank in range(1,sum(q)+1):
        ps=h.u.active_pairs();eligible=[]
        for p in ps:
            r=rule_of(h.u,p);c=list(h.counts(required(h,p)));c[r]+=1
            if all(a<=b for a,b in zip(c,q)):eligible.append(p)
            else:blocked+=1
        if not eligible:break
        for p in eligible:
            i=len(h.events);h.step(p,rank);r=h.events[-1]['rule'];h.rule_masks=tuple(m|(1<<i) if j==r else m for j,m in enumerate(h.rule_masks))
        h.ends.append(len(h.events))
    h.prepare();return h,blocked

def covers(h,q,B,cap=250000):
    """Enumerate necessary initial-square covers, with at most B spared squares."""
    stats=collections.Counter();solutions=set();seen=set();complete=True
    def rec(mask,skip):
        nonlocal complete
        if not complete:return
        key=(mask,skip)
        if key in seen:stats['memo']+=1;return
        if len(seen)>=cap:complete=False;return
        seen.add(key);stats['nodes']+=1
        remaining=[i for i,m in enumerate(h.hits) if not (m&mask or skip>>i&1)]
        if not remaining:
            solutions.add(mask);return
        # Fast optimistic lower bound: one event consumes at most two initial motifs.
        if len(remaining)-max(0,B-skip.bit_count())>2*(sum(q)-mask.bit_count()):stats['size_pruned']+=1;return
        choices=[]
        for i in remaining:
            opts=[]
            for j in bits(h.hits[i]):
                n=mask|h.events[j]['closure']
                if all(a<=b for a,b in zip(h.counts(n),q)):opts.append(n)
            choices.append((len(opts),i,opts))
        _,i,opts=min(choices,key=lambda x:(x[0],x[1]))
        for n in sorted(set(opts),key=lambda n:(n.bit_count(),n)):rec(n,skip)
        if skip.bit_count()<B:rec(mask,skip|1<<i)
    rec(0,0);return solutions,dict(stats),complete

def born_masks(h):
    return [(1<<i,sum(1<<j for j in {h.consumer[a] for a in e['born'] if a in h.consumer})) for i,e in enumerate(h.events) if e['born']]

def finish(h,R,P,q,K,initial,cap=200000):
    stats=collections.Counter();seen=set();B=len(blocks(P));target=canon(P);complete=True;witness=None;bm=born_masks(h)
    def rec(m):
        nonlocal complete,witness
        if not complete or witness:return
        if m in seen:stats['memo']+=1;return
        if len(seen)>=cap:complete=False;return
        seen.add(m);stats['nodes']+=1
        c=h.counts(m);left=tuple(a-b for a,b in zip(q,c));n=sum(left)
        live=sum(not m&x for x in h.hits)+sum(bool(m&b) and not m&x for b,x in bm)
        if live+left[0]-2*n>B:stats['motif_pruned']+=1;return
        if not n:
            if live>B:stats['motif_pruned']+=1;return
            u,tr,_=h.replay(R,m);stats['replayed']+=1
            k=(sum(q)-(phi(u)-phi(R)))//4
            if k!=K:stats['defect_rejected']+=1;stats['observed_defect_'+str(k)]+=1;return
            if len(blocks(u))!=B:stats['actual_motif_rejected']+=1;return
            if len(components(u))!=1:stats['component_rejected']+=1;return
            stats['topology_checked']+=1
            if canon(u)==target:witness=dict(trace=tr,final=u.state(),mask=m)
            return
        for i,e in enumerate(h.events):
            if m>>i&1 or not left[e['rule']] or e['closure']&~m != 1<<i:continue
            rec(m|1<<i)
            if not complete or witness:return
    for m in sorted(initial,key=lambda x:(-x.bit_count(),x)):
        rec(m)
        if not complete or witness:break
    return dict(stats=dict(stats),complete=complete,witness=witness)

def run():
    rows=[]
    for r in load('g168_repair.json')['rows']:
        R=clone(r['remainder']);P=clone(r['root']);B=len(blocks(P))
        for K in (1,2):
            q=quota(R,P,K);h,b=quota_wave(R,q);s,stats,complete=covers(h,q,B);print(r['label'],K,'horizon',len(h.events),len(h.ends),'cover',len(s),stats,complete,flush=True)
            f=finish(h,R,P,q,K,s) if complete else dict(complete=False,stats={},witness=None);print('finish',f['complete'],f['stats'],bool(f['witness']),flush=True)
            rows.append(dict(label=r['label'],K=K,quota=q,events=h.events,round_ends=h.ends,blocked=b,cover_stats=stats,cover_complete=complete,covers=len(s),finish=f));save('g169_ideals.json',dict(rows=rows))

if __name__=="__main__":run()
