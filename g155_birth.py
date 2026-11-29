"""All-born binary fission, both species, cross-product sibling precursors."""
import json,random,collections,itertools
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import clone,wires,components,same,product
from g064_recurrence import mapping
from g151_turnover import sub
from g136_product import path_to_max

def load(n):return json.loads(Path(n).read_text())
def expand(base,groups):
    u=Universe(capacity=8192,fuel=1000000);mods=[];mp={}
    assert set(a for q in groups for a in q)==set(base.agents)
    for a,b in groups:
        sp=base.agents[a];assert sp==base.agents[b];other='gamma' if sp=='delta' else 'delta'
        A,B,X,Y=[u.new_agent(s) for s in ('gamma','delta',other,other)];u.connect((A,0),(B,0))
        if sp=='delta':
            u.connect((B,1),(X,0));u.connect((B,2),(Y,0));m={(a,0):(A,1),(b,0):(A,2),(a,1):(X,2),(a,2):(Y,2),(b,1):(X,1),(b,2):(Y,1)}
        else:
            u.connect((A,1),(X,0));u.connect((A,2),(Y,0));m={(a,0):(B,1),(b,0):(B,2),(a,1):(X,1),(a,2):(Y,1),(b,1):(X,2),(b,2):(Y,2)}
        mp.update(m);mods.append(dict(target=(a,b),species=sp,source=(A,B),helpers=(X,Y),boundary=list(m.items())))
    for a,b in wires(base):u.connect(mp[a],mp[b])
    u.validate();return u,mods

class Observer:
    def __init__(self,base,groups):
        self.u,self.mods=expand(base,groups);self.shadow=clone(base);self.shadow.capacity=8192;self.shadow.fuel=1000000;self.labels={};self.unstarted=set(range(len(self.mods)));self.helpers={};self.stats=collections.Counter()
    def sources(self):return {tuple(self.mods[i]['source']):i for i in self.unstarted}
    def special(self):return set(self.sources())|set(self.helpers)
    def projection(self):
        # Independently contract helper splices and substitute unopened boundaries.
        from g145_rendezvous import certificate
        v=certificate(self.u,self.helpers)[0];mp={(a,i):(b,i) for a,b in self.labels.items() for i in range(3)};ags={b:v.agents[a] for a,b in self.labels.items()}
        for i in self.unstarted:
            m=self.mods[i];ags.update({a:m['species'] for a in m['target']});mp.update({q:p for p,q in m['boundary']})
        out=Universe(capacity=8192,fuel=1000000);out.agents=ags;out.next_id=self.shadow.next_id
        for a,b in wires(v):
            if a in mp or b in mp:assert a in mp and b in mp;out.connect(mp[a],mp[b])
        out.validate();return out
    def check(self):
        assert same(self.projection(),self.shadow);extra=2*len(self.unstarted)+2*len(self.helpers);assert len(self.u.agents)==len(self.shadow.agents)+extra;self.stats['projection_checks']+=1
        reg=[q for q in self.u.active_pairs() if q not in self.special()];assert all(set(q)<=set(self.labels) and tuple(sorted(self.labels[a] for a in q)) in self.shadow.active_pairs() for q in reg);self.stats['ordinary_options']+=len(reg)
    def step(self,q):
        u=self.u;n=u.next_id;src=self.sources();assert q in u.active_pairs();rule=u.rewrite(*q)
        if q in src:
            i=src[q];m=self.mods[i];self.unstarted.remove(i);assert rule=='gamma-delta';offset=0 if m['species']=='delta' else 2;self.labels.update(zip((n+offset,n+offset+1),m['target']));self.helpers.update({tuple(sorted((a,n+2-offset+j))):i for j,a in enumerate(m['helpers'])});self.stats['source_'+m['species']]+=1
        elif q in self.helpers:
            del self.helpers[q];assert rule in ('gamma-gamma','delta-delta');self.stats['helper_'+rule]+=1
        else:
            p=tuple(sorted(self.labels.pop(a) for a in q));m=self.shadow.next_id;assert self.shadow.rewrite(*p)==rule;self.labels.update(zip(range(n,u.next_id),range(m,self.shadow.next_id)));self.stats['ordinary']+=1;self.stats['ordinary_before_completion']+=bool(self.special())
    
def groups_for(base,parts):
    groups=[]
    for sp in ('gamma','delta'):
        a,b=[sorted(x for x in g if base.agents[x]==sp) for g in parts];n=min(len(a),len(b));groups+=list(zip(a[:n],b[:n]));rem=a[n:]+b[n:];assert len(rem)%2==0;groups+=list(zip(rem[::2],rem[1::2]))
    return groups

def case(a,b,seed):
    base,parts=product(clone(a['min_state']),clone(b['min_state']));groups=groups_for(base,parts);root,mods=expand(base,groups);assert len(components(root))==1;assert all(g in root.agents for m in mods for g in m['source']+m['helpers']);bound=a['maximum']+b['maximum']+4*len(mods);rng=random.Random(seed)
    # Construct only with native precursor operations; record co-birth lineage.
    o=Observer(base,groups);births=[];trace=[];peak=len(o.u.agents);o.check()
    while o.special():
        q=rng.choice(sorted(o.special()&set(o.u.active_pairs())));src=o.sources();n=o.u.next_id
        if q in src:
            m=o.mods[src[q]];off=0 if m['species']=='delta' else 2;births.append(dict(module=src[q],targets=m['target'],newborn=(n+off,n+off+1),source=q))
        o.step(q);o.check();trace.append(q);peak=max(peak,len(o.u.agents));assert peak<=bound
    final=o.u.state();assert len(components(o.u))==2 and not set(o.u.agents)&set(root.agents);assert set(o.u.agents)=={v for z in births for v in z['newborn']};assert same(o.shadow,base);assert len(trace)==3*len(mods)
    for g in parts:assert set(o.labels[a] for a in next(c for c in components(o.u) if o.labels[min(c)] in g))==g
    cross=sum((x in parts[0])!=(y in parts[0]) for x,y in groups)
    # Native independent exact maximum attainment after completion.
    paths=[path_to_max(r) for r in (a,b)];maxtrace=[];ids={t:x for x,t in o.labels.items()}
    for row,g,path in zip((a,b),parts,paths):
        mp={x:ids[y] for x,y in zip(sorted(clone(row['min_state']).agents),sorted(g))}
        for p,new in path:
            q=tuple(sorted(mp[x] for x in p));n=o.u.next_id;o.u.rewrite(*q);mp.update(zip(new,range(n,o.u.next_id)));maxtrace.append(q)
    assert len(o.u.agents)==a['maximum']+b['maximum'];assert len(components(o.u))==2;max_state=o.u.state()
    # Unfiltered schedulers, then finite completion if needed; exact shadow at every event.
    trials=[]
    for j in range(3):
        o=Observer(base,groups);ts=[];pk=len(o.u.agents);finish=None;o.check()
        for i in range(160):
            ps=o.u.active_pairs();assert ps
            elig=o.special()&set(ps);q=rng.choice(sorted(elig) if i>=96 and elig else ps);o.step(q);o.check();ts.append(q);pk=max(pk,len(o.u.agents));assert pk<=bound
            if not o.special() and finish is None:finish=i+1
        assert finish is not None and len(components(o.u))==2 and not set(o.u.agents)&set(root.agents)
        trials.append(dict(trace=ts,final=o.u.state(),peak=pk,completion=finish,stats=dict(o.stats)))
    return dict(pair=(a['id'],b['id']),root=root.state(),target=base.state(),groups=groups,parts=[sorted(g) for g in parts],modules=mods,trace=trace,final=final,births=births,cross_births=cross,peak=peak,bound=bound,product_maximum=a['maximum']+b['maximum'],product_minimum=a['minimum']+b['minimum'],max_trace=maxtrace,max_state=max_state,trials=trials)

if __name__=='__main__':
    rows=load('g136_cores.json')['rows'];rng=random.Random(155010);out=[]
    for a,b in itertools.combinations_with_replacement(rows,2):
        r=case(a,b,rng.randrange(2**32));out.append(r);print(r['pair'],len(r['root']['agents']),r['cross_births'],r['bound'],flush=True)
    Path('g155_birth.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n');print('done',len(out),flush=True)
