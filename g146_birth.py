"""Native precursor substitution for arbitrary pairs of delta agents; exact shadow projection."""
import json,random,itertools
from collections import Counter
from g145_rendezvous import clone,wires,same,certificate,native,Universe

def expand(base,groups):
    u=clone(base);groups=[tuple(g) for g in groups];dead={a for g in groups for a in g};assert len(dead)==2*len(groups)
    old=wires(u);u.wires={};m=[];mp={}
    for a,b in groups:
        assert u.agents[a]==u.agents[b]=='delta';del u.agents[a],u.agents[b]
        A,B,X,Y=[u.new_agent(s) for s in ('gamma','delta','gamma','gamma')]
        u.connect((A,0),(B,0));u.connect((B,1),(X,0));u.connect((B,2),(Y,0))
        mapping={(a,0):(A,1),(b,0):(A,2),(a,1):(X,2),(a,2):(Y,2),(b,1):(X,1),(b,2):(Y,1)}
        mp.update(mapping);m.append(dict(target=(a,b),source=(A,B),helpers=(X,Y),boundary=[(p,q) for p,q in mapping.items()]))
    for a,b in old:u.connect(mp.get(a,a),mp.get(b,b))
    u.validate();return u,m

class Observer:
    def __init__(self,base,groups):
        self.u,self.mods=expand(base,groups);self.shadow=clone(base);self.labels={a:a for a in self.u.agents if a in base.agents};self.unstarted=set(range(len(self.mods)));self.helpers={};self.stats=Counter()
    def source_options(self):return {tuple(self.mods[i]['source']):i for i in self.unstarted}
    def special(self):return set(self.source_options())|set(self.helpers)
    def projection(self):
        # Independent strand contraction of remaining helper annihilations, followed by
        # direct boundary substitution for each source not yet fired. No native rewrite.
        v=certificate(self.u,self.helpers)[0];mp={(a,i):(b,i) for a,b in self.labels.items() for i in range(1 if v.agents[a]=='epsilon' else 3)};ags={b:v.agents[a] for a,b in self.labels.items()}
        for i in self.unstarted:
            m=self.mods[i];ags.update({a:'delta' for a in m['target']});mp.update({tuple(q):tuple(p) for p,q in m['boundary']})
        out=Universe(capacity=v.capacity,fuel=v.fuel);out.agents=ags;out.next_id=self.shadow.next_id
        for a,b in wires(v):
            if a in mp or b in mp:assert a in mp and b in mp;out.connect(mp[a],mp[b])
        out.validate();return out
    def native_projection(self):
        v=clone(self.u);labels=self.labels.copy();hp=set(self.helpers)
        for i in sorted(self.unstarted):
            m=self.mods[i];n=v.next_id;assert v.rewrite(*m['source'])=='gamma-delta';labels.update(zip((n,n+1),m['target']));hp.update(tuple(sorted((a,n+2+j))) for j,a in enumerate(m['helpers']))
        for q in sorted(hp):assert v.rewrite(*q)=='gamma-gamma'
        assert set(labels)==set(v.agents);out=Universe(capacity=v.capacity,fuel=v.fuel);out.agents={labels[a]:s for a,s in v.agents.items()};out.next_id=self.shadow.next_id
        for (a,i),(b,j) in wires(v):out.connect((labels[a],i),(labels[b],j))
        out.validate();return out
    def step(self,q):
        u=self.u;n=u.next_id;src=self.source_options();special=q in self.special();assert q in u.active_pairs()
        rule=u.rewrite(*q)
        if q in src:
            i=src[q];m=self.mods[i];self.unstarted.remove(i);assert rule=='gamma-delta';self.labels.update(zip((n,n+1),m['target']));self.helpers.update({tuple(sorted((a,n+2+j))):i for j,a in enumerate(m['helpers'])});self.stats['sources']+=1
        elif q in self.helpers:
            del self.helpers[q];assert rule=='gamma-gamma';self.stats['helpers']+=1
        else:
            p=tuple(sorted(self.labels.pop(a) for a in q));m=self.shadow.next_id;assert self.shadow.rewrite(*p)==rule;self.labels.update(zip(range(n,u.next_id),range(m,self.shadow.next_id)));self.stats['ordinary_'+rule]+=1
            return p
        return None
    def check(self):
        assert same(self.projection(),self.shadow);assert same(self.native_projection(),self.shadow)
        # Each unopened module has 2 excess agents; each helper pair 2.
        extra=2*len(self.unstarted)+2*len(self.helpers);assert len(self.u.agents)==len(self.shadow.agents)+extra
        regular=[q for q in self.u.active_pairs() if q not in self.special()];assert all(set(q)<=set(self.labels) for q in regular);assert all(tuple(sorted(self.labels[a] for a in q)) in self.shadow.active_pairs() for q in regular)
        self.stats['projection_checks']+=1;self.stats['ordinary_options']+=len(regular);return extra

def groups_for(r,mode):
    # Group by increasing allocated IDs, not by future interaction partners.
    relays=sorted({a for q in r['relay_pairs'] for a in q});taps=sorted({a for q in r['tap_pairs'] for a in q});ids=relays if mode=='relay' else taps if mode=='tap' else taps+relays
    return [tuple(ids[i:i+2]) for i in range(0,len(ids),2)]

def trial(r,mode,seed,steps=128):
    o=Observer(clone(r['root']),groups_for(r,mode));root=o.u.state();pending={tuple(q) for q in r['gate_pairs']+r['tap_pairs']+r['relay_pairs']};ref=clone(r['initial_projection']);assert same(certificate(o.shadow,pending)[0],ref);assert o.check()==2*len(o.mods)
    rng=random.Random(seed);trace=[];peak=len(o.u.agents);bound=r['bound']+4*len(o.mods);completion=None;counts=Counter();mods_done=None;first_tap=None;first_gate=None;first_relay=None
    for j in range(steps):
        opts=o.u.active_pairs();special=o.special();reg=[q for q in opts if q not in special];birth=[q for q in opts if q in special];assert opts
        # Delay modules for 24 steps, then mix freely; force prescribed progress late.
        designated=[q for q in reg if tuple(sorted(o.labels[a] for a in q)) in pending]
        pool=reg if j<24 and reg else (birth+designated) if j>=64 and (birth or designated) else opts
        q=rng.choice(pool);before=bool(o.special());p=o.step(q);trace.append(q)
        if p is not None:
            if p in pending:
                pending.remove(p);typ='tap' if p in {tuple(x) for x in r['tap_pairs']} else 'relay' if p in {tuple(x) for x in r['relay_pairs']} else 'gate';counts[typ]+=1
                if before:counts[typ+'_before_modules_complete']+=1
                if typ=='tap' and first_tap is None:first_tap=j+1
                if typ=='gate' and first_gate is None:first_gate=j+1
                if typ=='relay' and first_relay is None:first_relay=j+1
            # Ref uses same shadow IDs, including new allocations; annihilations have no births.
            if p not in {tuple(x) for x in r['gate_pairs']+r['tap_pairs']+r['relay_pairs']}:
                sp={ref.agents[a] for a in p};ref.next_id=o.shadow.next_id-(4 if sp=={'gamma','delta'} else 0);ref.rewrite(*p);counts['continuation']+=1
        extra=o.check();assert extra<=4*len(o.mods);assert same(certificate(o.shadow,pending)[0],ref);assert len(o.u.agents)==len(ref.agents)+2*len(pending)+extra;assert len(o.u.agents)<=bound;peak=max(peak,len(o.u.agents))
        if not o.special() and mods_done is None:mods_done=j+1
        if not pending and not o.special() and completion is None:completion=j+1
    assert completion and not pending and not o.special();assert same(o.shadow,ref)
    return dict(parent=r['parent'],branch=r['branch'],mode=mode,modules=o.mods,base=r['root'],initial_projection=r['initial_projection'],pending=r['gate_pairs']+r['tap_pairs']+r['relay_pairs'],root=root,trace=trace,output=o.u.state(),stats=dict(o.stats),counts=dict(counts),bound=bound,base_bound=r['bound'],peak=peak,completion=completion,modules_done=mods_done,first_tap=first_tap,first_gate=first_gate,first_relay=first_relay,seed=seed)

def main():
    rows=json.load(open('g145_rendezvous.json'))['rows'];out=[];rng=random.Random(146001)
    for parent in ('parent','72','264','278','371'):
        for branch in range(3):
            r=next(r for r in rows if r['parent']==parent and r['branch']==branch and r['initial_taps']==0)
            for mode in ('relay','tap','both'):out.append(trial(r,mode,rng.randrange(2**32)))
        print(parent,len(out),flush=True)
    s=Counter();c=Counter()
    for r in out:s.update(r['stats']);c.update(r['counts'])
    json.dump(dict(rows=out,stats=dict(s),counts=dict(c)),open('g146_birth.json','w'),indent=2);print(dict(s),dict(c),flush=True)
if __name__=='__main__':main()
