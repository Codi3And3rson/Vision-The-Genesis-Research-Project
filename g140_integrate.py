"""Two native parent readouts composed as a two-lane permutation bus."""
import itertools,json,random
from collections import Counter
from genesis_kernel import Universe
from g135_identity import clone
from g136_interfaces import cut,wirelist
from g136_cores import components
from g139_search import ends,pairing
from g139_coupling import gate_pairs
from g138_signals import delayed
from g138_check import ideals
from g134_demo import mapped


def install_two(u,ps,f):
    es=[ends(u,p) for p in ps];assert all(es)
    ids=set(sum((list(p) for p in ps),[]));assert len(ids)==4 and len(set(es[0]+es[1]+list(f)))==12 and not any(x[0] in ids for x in es[0]+es[1])
    rs=[[u.new_agent('delta') for _ in range(4)] for p in ps]
    for p,e,rr in zip(ps,es,rs):
        for (a,i),b,r in zip(((a,i) for a in p for i in (1,2)),e,rr):
            cut(u,(a,i),b);u.connect((a,i),(r,0));u.connect((r,1),b)
    for i in range(2):
        u.connect((rs[0][i],2),f[i]);u.connect((rs[0][i+2],2),(rs[1][i],2));u.connect((rs[1][i+2],2),f[i+2])
    u.validate();return rs


def local():
    rows=[]
    # 6 events, two independent three-event modules. Enumerate all construction event subsets.
    for ss in itertools.product(('delta','gamma'),repeat=2):
        u=Universe(capacity=100,fuel=100);ps=[];ep=[]
        for s in ss:
            p=tuple(u.new_agent(s) for _ in range(2));ps.append(p);u.connect((p[0],0),(p[1],0));e=[(u.new_agent('epsilon'),0) for _ in range(4)];ep.append(e)
            for x,y in zip(((a,i) for a in p for i in (1,2)),e):u.connect(x,y)
        f=[(u.new_agent('epsilon'),0) for _ in range(4)];rs=install_two(u,ps,f);initial=u.state();seq=[]
        for s,p,r in zip(ss,ps,rs):
            for q in [p,*gate_pairs(s,r)]:u.rewrite(*q);seq.append(q)
        bit='gamma' if ss.count('gamma')%2 else 'delta';assert {frozenset(w) for w in wirelist(u)}==pairing(ss[0],ep[0])|pairing(ss[1],ep[1])|pairing(bit,f)
        assert len(u.agents)==12
        z=ideals(dict(initial=initial,sequence=seq));assert z['linear_extensions']==80
        rows.append(dict(symbols=ss,output=bit,**z))
    return rows


def candidates(core):
    u=clone(core['core']['initial']);tr=list(map(tuple,core['core']['trace']));states=[];ann=[]
    for k,p in enumerate(tr):
        states.append(clone(u))
        if u.agents[p[0]]==u.agents[p[1]] and ends(u,p):ann.append(k)
        u.rewrite(*p)
    for j,v in enumerate(states):
        for a,b in itertools.combinations([k for k in ann if k>=j and set(tr[k])<=set(v.agents) and ends(v,tr[k])],2):
            p,q=tr[a],tr[b];ep=ends(v,p)+ends(v,q);ids=set(p+q)
            if len(ids)!=4 or len(set(ep))!=8 or any(x[0] in ids for x in ep):continue
            yield j,a,b,tuple(v.agents[tr[k][0]] for k in (a,b)),v,tr


def build(core,choice,c):
    j,a,b,ss,parent,tr=c;d,g=choice['branches'];bit='gamma' if ss.count('gamma')%2 else 'delta';branch=d if bit=='delta' else g
    u=clone(d['initial']);sel=d['selector'];f=[u.wires[(x,i)] for x in sel for i in (1,2)]
    for x,y in wirelist(u):
        if x[0] in sel or y[0] in sel:cut(u,x,y)
    for x in sel:del u.agents[x]
    rids=set(u.agents);resource_signature=[sorted(u.agents.items()),wirelist(u),f]
    pm={x:u.new_agent(s) for x,s in sorted(parent.agents.items())}
    for (x,i),(y,l) in wirelist(parent):u.connect((pm[x],i),(pm[y],l))
    ps=[tuple(sorted(pm[x] for x in tr[k])) for k in (a,b)];rs=install_two(u,ps,f);root=clone(u);assert len(components(u))==1
    pv=clone(parent);seq=[];rules=[];pops=[len(u.agents)];signal_indices=[];preenabled=[tr[k] in parent.active_pairs() for k in (a,b)]
    def step(q):
        q=tuple(sorted(q));seq.append(q);rules.append(u.rewrite(*q));pops.append(len(u.agents))
    for k in range(j,b+1):
        q=tr[k];p=tuple(sorted(pm[x] for x in q));n=u.next_id;m=pv.next_id;step(p);pv.rewrite(*q);pm.update(zip(range(m,pv.next_id),range(n,u.next_id)))
        if k in (a,b):
            signal_indices.append(len(seq)-1);i=(a,b).index(k)
            for t in gate_pairs(ss[i],rs[i]):step(t)
    rv=clone(d['initial']);rv.agents[sel[0]]=bit;rv.agents[sel[1]]=bit;rv.rewrite(*sel)
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|rv.agents)
    assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|rv.wires)
    ren={x:x for x in rids};births=[]
    for q in d['sequence'][:3]:
        n=u.next_id;m=rv.next_id;step([ren[x] for x in q]);rv.rewrite(*q);ren.update(zip(range(m,rv.next_id),range(n,u.next_id)));births.extend(range(n,u.next_id))
    target=clone(branch['output']);assert rv.agents==target.agents and rv.wires==target.wires
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|{ren[x]:s for x,s in target.agents.items()})
    assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|{(ren[x],i):(ren[y],l) for (x,i),(y,l) in target.wires.items()});assert len(components(u))==3
    z=clone(pv)
    for q in tr[b+1:]:z.rewrite(*q)
    assert mapped(clone(core['core']['initial']),z,{int(x):y for x,y in core['core']['mapping'].items()})
    ub=core['maximum']+branch['output_bound'];return dict(parent=core['id'],variant=choice['variant'],start_phase=j,tap_phases=[a,b],symbols=ss,output_symbol=bit,preenabled=preenabled,initial=root.state(),sequence=seq,rules=rules,populations=pops,signal_indices=signal_indices,output=u.state(),parent_after=pv.state(),parent_mapping=pm,resource_signature=resource_signature,relays=rs,parent_taps=ps,parent_boundary_verified=True,daughter_ceiling=branch['recurrent_product_ceiling'],parent_ceiling=core['maximum'],output_bound=ub,root_upper_bound=ub+2*sum(x!='gamma-delta' for x in rules),daughter_newborns=sorted(set(births)&set(u.agents)))


def run():
    rng=random.Random(140001);rows=[];survey=[];choices=json.load(open('g137_selector.json'))['rows'];choice=choices[1]
    for core in json.load(open('g136_cores.json'))['rows']:
        cs=list(candidates(core));counts=Counter(''.join(x[0] for x in c[3]) for c in cs);survey.append(dict(parent=core['id'],candidates=len(cs),symbols=dict(counts),start_phases=len(set(c[0] for c in cs))))
        for ss in itertools.product(('delta','gamma'),repeat=2):
            group=[c for c in cs if c[3]==ss]
            if not group:continue
            selected=sorted(group,key=lambda c:(c[2]-c[0],c[0],c[1]))
            # Minimum latency and maximum latency, not chosen by outcome after fixing input word.
            for c in (selected[0],selected[-1]):
                r=build(core,choice,c);r['trials']=[delayed(r,rng,k,128) for k in (0,64,256)];rows.append(r)
        print(core['id'],counts,len(rows),flush=True)
    assert all(x['resource_signature']==rows[0]['resource_signature'] for x in rows)
    return dict(local=local(),survey=survey,rows=rows)
if __name__=='__main__':json.dump(run(),open('g140_integrate.json','w'),indent=2)
