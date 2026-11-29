"""Native three-lane bus with spatially noncommuting transpositions."""
import itertools,json,random
from genesis_kernel import Universe
from g135_identity import clone
from g136_interfaces import cut,wirelist
from g139_search import ends,pairing
from g139_coupling import gate_pairs
from g140_chain import candidates
from g138_signals import delayed
from g138_check import ideals
from g134_demo import mapped
from g136_cores import components

def perm(ss,axes):
    p=list(range(3))
    for s,(a,b) in zip(ss,axes):
        if s=='gamma':p=[b if x==a else a if x==b else x for x in p]
    return p

def install(u,ps,inp,out,axes,closure=None):
    # A wire directly bypasses the spectator lane. A missing boundary pair is closed internally.
    es=[ends(u,p) for p in ps];ids=set(sum((list(p) for p in ps),[]));assert len(ids)==2*len(ps) and len(set(sum(es,[])))==4*len(ps) and not any(x[0] in ids for x in sum(es,[]))
    rs=[[u.new_agent('delta') for _ in range(4)] for p in ps]
    for p,e,rr in zip(ps,es,rs):
        for (a,i),b,r in zip(((a,i) for a in p for i in (1,2)),e,rr):
            cut(u,(a,i),b);u.connect((a,i),(r,0));u.connect((r,1),b)
    for lane in range(3):
        path=[inp[lane]]
        for r,ax in zip(rs,axes):
            if lane in ax:
                j=ax.index(lane);path.extend([(r[j],2),(r[j+2],2)])
        path.append(out[lane]);assert len(path)>=4 # all lanes touched
        # keep endpoints of internal closure for later connection
        for a,b in zip(path[::2],path[1::2]):
            if a is None:assert b is not None;ca=b
            elif b is None:cb=a
            else:u.connect(a,b)
    if closure:u.connect(ca,cb)
    u.validate();return rs

def collapse(p,ii=2,oo=2):
    # Close input ii to output oo; follow the resulting path, discarding isolated loop.
    ins=[i for i in range(3) if i!=ii];outs=[i for i in range(3) if i!=oo];v=[]
    for i in ins:
        j=p[i]
        if j==oo:j=p[ii]
        v.append(outs.index(j))
    return 'delta' if v==[0,1] else 'gamma'

def local():
    rows=[]
    for axes in (((0,1),(1,2)),((1,2),(0,1)),((0,1),(1,2),(0,1))):
        for ss in itertools.product(('delta','gamma'),repeat=len(axes)):
            u=Universe(capacity=100,fuel=100);ps=[];ep=[]
            for s in ss:
                p=tuple(u.new_agent(s) for _ in range(2));ps.append(p);u.connect((p[0],0),(p[1],0));e=[(u.new_agent('epsilon'),0) for _ in range(4)];ep.append(e)
                for a,b in zip(((a,i) for a in p for i in (1,2)),e):u.connect(a,b)
            inp=[(u.new_agent('epsilon'),0) for _ in range(3)];out=[(u.new_agent('epsilon'),0) for _ in range(3)];rs=install(u,ps,inp,out,axes);initial=u.state();seq=[]
            for s,p,r in zip(ss,ps,rs):
                for q in [p,*gate_pairs(s,r)]:u.rewrite(*q);seq.append(q)
            pi=perm(ss,axes);assert {frozenset(w) for w in wirelist(u)}==set().union(*(pairing(s,e) for s,e in zip(ss,ep)),{frozenset((inp[i],out[pi[i]])) for i in range(3)})
            z=ideals(dict(initial=initial,sequence=seq));rows.append(dict(axes=axes,symbols=ss,permutation=pi,**z))
    assert len({tuple(r['permutation']) for r in rows if len(r['axes'])==3})==6
    return rows

def build(core,choice,c,axes):
    j,ks,ss,parent,tr=c;d,g=choice['branches'];pi=perm(ss,axes);bit=collapse(pi);branch=d if bit=='delta' else g
    u=clone(d['initial']);sel=d['selector'];f=[u.wires[(x,i)] for x in sel for i in (1,2)]
    for x,y in wirelist(u):
        if x[0] in sel or y[0] in sel:cut(u,x,y)
    for x in sel:del u.agents[x]
    rids=set(u.agents);sig=[sorted(u.agents.items()),wirelist(u),f];pm={x:u.new_agent(s) for x,s in sorted(parent.agents.items())}
    for (x,i),(y,l) in wirelist(parent):u.connect((pm[x],i),(pm[y],l))
    ps=[tuple(sorted(pm[x] for x in tr[k])) for k in ks];rs=install(u,ps,f[:2]+[None],f[2:]+[None],axes,True);root=clone(u);assert len(components(root))==1
    pv=clone(parent);seq=[];rules=[];pops=[len(u.agents)]
    def step(q):
        q=tuple(sorted(q));seq.append(q);rules.append(u.rewrite(*q));pops.append(len(u.agents))
    for k in range(j,ks[-1]+1):
        q=tr[k];p=tuple(sorted(pm[x] for x in q));n=u.next_id;m=pv.next_id;step(p);pv.rewrite(*q);pm.update(zip(range(m,pv.next_id),range(n,u.next_id)))
        if k in ks:
            i=ks.index(k)
            for t in gate_pairs(ss[i],rs[i]):step(t)
    rv=clone(d['initial']);rv.agents[sel[0]]=bit;rv.agents[sel[1]]=bit;rv.rewrite(*sel)
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|rv.agents);assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|rv.wires)
    ren={a:a for a in rids}
    for q in d['sequence'][:3]:
        n=u.next_id;m=rv.next_id;step([ren[x] for x in q]);rv.rewrite(*q);ren.update(zip(range(m,rv.next_id),range(n,u.next_id)))
    target=clone(branch['output']);assert rv.agents==target.agents and rv.wires==target.wires
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|{ren[x]:s for x,s in target.agents.items()});assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|{(ren[x],i):(ren[y],l) for (x,i),(y,l) in target.wires.items()});assert len(components(u))==3
    z=clone(pv)
    for q in tr[ks[-1]+1:]:z.rewrite(*q)
    assert mapped(clone(core['core']['initial']),z,{int(x):y for x,y in core['core']['mapping'].items()})
    ub=core['maximum']+branch['output_bound'];return dict(parent=core['id'],start_phase=j,tap_phases=ks,symbols=ss,axes=axes,permutation=pi,output_symbol=bit,initial=root.state(),sequence=seq,rules=rules,populations=pops,output=u.state(),resource_signature=sig,relays=rs,parent_taps=ps,parent_boundary_verified=True,daughter_ceiling=branch['recurrent_product_ceiling'],parent_ceiling=core['maximum'],output_bound=ub,root_upper_bound=ub+2*sum(x!='gamma-delta' for x in rules))

def run():
    rng=random.Random(141001);rows=[];choice=json.load(open('g137_selector.json'))['rows'][1]
    for core in json.load(open('g136_cores.json'))['rows']:
        for n,axes in ((2,((0,1),(1,2))),(3,((0,1),(1,2),(0,1)))):
            cs=list(candidates(core,n));words=sorted(set(c[2] for c in cs))
            for ss in words:
                c=min((c for c in cs if c[2]==ss),key=lambda c:(c[1][-1]-c[0],c[0],c[1]));r=build(core,choice,c,axes);r['trials']=[delayed(r,rng,k,128) for k in (0,64,256)];rows.append(r)
            print(core['id'],n,len(words),flush=True)
    assert all(r['resource_signature']==rows[0]['resource_signature'] for r in rows)
    return dict(local=local(),rows=rows)
if __name__=='__main__':json.dump(run(),open('g141_bus.json','w'),indent=2)
