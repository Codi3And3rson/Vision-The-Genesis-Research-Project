"""General native serial integration and relay-blocking interventions."""
import json,itertools,random
from genesis_kernel import Universe
from g135_identity import clone
from g136_interfaces import cut,wirelist
from g136_cores import components
from g139_search import ends,pairing
from g139_coupling import gate_pairs
from g138_check import ideals
from g138_signals import delayed
from g134_demo import mapped


def install_chain(u,ps,f):
    es=[ends(u,p) for p in ps];assert all(es);ids=set(sum((list(p) for p in ps),[]));e=sum(es,[]);assert len(ids)==2*len(ps) and len(set(e+list(f)))==4*len(ps)+4 and not any(x[0] in ids for x in e)
    rs=[[u.new_agent('delta') for _ in range(4)] for p in ps]
    for p,e,rr in zip(ps,es,rs):
        for (a,i),b,r in zip(((a,i) for a in p for i in (1,2)),e,rr):
            cut(u,(a,i),b);u.connect((a,i),(r,0));u.connect((r,1),b)
    for i in range(2):
        u.connect((rs[0][i],2),f[i]);u.connect((rs[-1][i+2],2),f[i+2])
        for a,b in zip(rs,rs[1:]):u.connect((a[i+2],2),(b[i],2))
    u.validate();return rs


def local():
    rows=[]
    for n in (3,4):
        for ss in itertools.product(('delta','gamma'),repeat=n):
            u=Universe(capacity=100,fuel=100);ps=[];ep=[]
            for s in ss:
                p=tuple(u.new_agent(s) for _ in range(2));ps.append(p);u.connect((p[0],0),(p[1],0));e=[(u.new_agent('epsilon'),0) for _ in range(4)];ep.append(e)
                for a,b in zip(((a,i) for a in p for i in (1,2)),e):u.connect(a,b)
            f=[(u.new_agent('epsilon'),0) for _ in range(4)];rs=install_chain(u,ps,f);initial=u.state();seq=[]
            for s,p,r in zip(ss,ps,rs):
                for q in [p,*gate_pairs(s,r)]:u.rewrite(*q);seq.append(q)
            bit='gamma' if ss.count('gamma')%2 else 'delta';assert {frozenset(w) for w in wirelist(u)}==set().union(*(pairing(s,e) for s,e in zip(ss,ep)),pairing(bit,f))
            z=ideals(dict(initial=initial,sequence=seq));from math import factorial
            assert z['ideals']==5**n and z['linear_extensions']==factorial(3*n)//(3**n)
            rows.append(dict(symbols=ss,output=bit,**z))
        print('local',n,len(rows),flush=True)
    return rows


def candidates(core,n):
    u=clone(core['core']['initial']);tr=list(map(tuple,core['core']['trace']));states=[];ann=[]
    for k,p in enumerate(tr):
        states.append(clone(u))
        if u.agents[p[0]]==u.agents[p[1]] and ends(u,p):ann.append(k)
        u.rewrite(*p)
    for j,v in enumerate(states):
        for ks in itertools.combinations([k for k in ann if k>=j and set(tr[k])<=set(v.agents) and ends(v,tr[k])],n):
            ps=[tr[k] for k in ks];ep=sum([ends(v,p) for p in ps],[]);ids=set(sum([list(p) for p in ps],[]))
            if len(ids)!=2*n or len(set(ep))!=4*n or any(x[0] in ids for x in ep):continue
            yield j,ks,tuple(v.agents[tr[k][0]] for k in ks),v,tr


def build(core,choice,c):
    j,ks,ss,parent,tr=c;d,g=choice['branches'];bit='gamma' if ss.count('gamma')%2 else 'delta';branch=d if bit=='delta' else g
    u=clone(d['initial']);sel=d['selector'];f=[u.wires[(x,i)] for x in sel for i in (1,2)]
    for x,y in wirelist(u):
        if x[0] in sel or y[0] in sel:cut(u,x,y)
    for x in sel:del u.agents[x]
    rids=set(u.agents);resource_signature=[sorted(u.agents.items()),wirelist(u),f];pm={x:u.new_agent(s) for x,s in sorted(parent.agents.items())}
    for (x,i),(y,l) in wirelist(parent):u.connect((pm[x],i),(pm[y],l))
    ps=[tuple(sorted(pm[x] for x in tr[k])) for k in ks];rs=install_chain(u,ps,f);root=clone(u);assert len(components(root))==1
    pv=clone(parent);seq=[];rules=[];pops=[len(u.agents)];preenabled=[tr[k] in parent.active_pairs() for k in ks]
    def step(q):
        q=tuple(sorted(q));seq.append(q);rules.append(u.rewrite(*q));pops.append(len(u.agents))
    for k in range(j,ks[-1]+1):
        q=tr[k];p=tuple(sorted(pm[x] for x in q));n=u.next_id;m=pv.next_id;step(p);pv.rewrite(*q);pm.update(zip(range(m,pv.next_id),range(n,u.next_id)))
        if k in ks:
            i=ks.index(k)
            for t in gate_pairs(ss[i],rs[i]):step(t)
    rv=clone(d['initial']);rv.agents[sel[0]]=bit;rv.agents[sel[1]]=bit;rv.rewrite(*sel)
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|rv.agents);assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|rv.wires)
    ren={x:x for x in rids};births=[]
    for q in d['sequence'][:3]:
        n=u.next_id;m=rv.next_id;step([ren[x] for x in q]);rv.rewrite(*q);ren.update(zip(range(m,rv.next_id),range(n,u.next_id)));births.extend(range(n,u.next_id))
    target=clone(branch['output']);assert rv.agents==target.agents and rv.wires==target.wires
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|{ren[x]:s for x,s in target.agents.items()});assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|{(ren[x],i):(ren[y],l) for (x,i),(y,l) in target.wires.items()});assert len(components(u))==3
    z=clone(pv)
    for q in tr[ks[-1]+1:]:z.rewrite(*q)
    assert mapped(clone(core['core']['initial']),z,{int(x):y for x,y in core['core']['mapping'].items()})
    ub=core['maximum']+branch['output_bound'];return dict(parent=core['id'],variant=choice['variant'],start_phase=j,tap_phases=ks,symbols=ss,output_symbol=bit,preenabled=preenabled,initial=root.state(),sequence=seq,rules=rules,populations=pops,output=u.state(),parent_after=pv.state(),parent_mapping=pm,resource_signature=resource_signature,relays=rs,parent_taps=ps,parent_boundary_verified=True,daughter_ceiling=branch['recurrent_product_ceiling'],parent_ceiling=core['maximum'],output_bound=ub,root_upper_bound=ub+2*sum(x!='gamma-delta' for x in rules),daughter_newborns=sorted(set(births)&set(u.agents)))


def blocked(r,rng):
    out=[]
    for stage,rs in enumerate(r['relays']):
        u=clone(r['initial']);x=rs[0];a=(x,0);b=u.wires[a];cut(u,a,b);steps=0;peak=len(u.agents)
        for _ in range(128):
            p=u.active_pairs()
            if not p:break
            assert all(x not in q for q in p);u.rewrite(*rng.choice(p));steps+=1;peak=max(peak,len(u.agents));assert x in u.agents and a not in u.wires and peak<=r['root_upper_bound']
        out.append(dict(stage=stage,relay=x,steps=steps,peak=peak,blocked=True))
    return out


def run():
    from collections import Counter
    rng=random.Random(140003);rows=[];survey=[];choice=json.load(open('g137_selector.json'))['rows'][1];cores=json.load(open('g136_cores.json'))['rows']
    for core in cores:
        for n in (3,4):
            cs=list(candidates(core,n));counts=Counter(''.join(x[0] for x in c[2]) for c in cs);survey.append(dict(parent=core['id'],stages=n,candidates=len(cs),symbols=dict(counts)))
            for word in sorted(counts):
                c=min((x for x in cs if ''.join(s[0] for s in x[2])==word),key=lambda x:(x[1][-1]-x[0],x[0],x[1]));r=build(core,choice,c);r['trials']=[delayed(r,rng,k,128) for k in (0,64,256)];rows.append(r)
            print(core['id'],n,len(cs),len(rows),flush=True)
    two=json.load(open('g140_integrate.json'))['rows'];blocks=[dict(parent=r['parent'],tap_phases=r['tap_phases'],tests=blocked(r,rng)) for r in two+rows]
    assert all(json.dumps(x['resource_signature'])==json.dumps(two[0]['resource_signature']) for x in rows)
    z=dict(survey=survey,rows=rows,blocks=blocks);json.dump(z,open('g140_chain.json','w'));z['local']=local();return z
if __name__=='__main__':json.dump(run(),open('g140_chain.json','w'),indent=2)
