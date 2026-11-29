"""Matched prospective consumption readout, with no pair predetermined in the interface."""
import json,itertools,random
from collections import defaultdict,Counter
from g141_motifs import match_of
from g135_identity import clone
from g140_fingerprint import template
from g136_interfaces import cut,wirelist
from g139_search import ends
from g138_signals import delayed
from g134_demo import mapped
from g136_cores import components


def placements(w,first_only=False):
    states,tr,kinds,*_=template(w)
    for j,v in enumerate(states):
        if first_only and j>0:break
        active=set(v.active_pairs());eligible=[(k,p) for k,p in enumerate(tr) if k>=j and kinds[k]=='delta' and set(p)<=set(v.agents) and ends(v,p) and p not in active]
        for (k,p),(l,q) in itertools.combinations(eligible,2):
            aa=p+q;ep=ends(v,p)+ends(v,q)
            if len(set(aa))!=4 or len(set(ep))!=8 or any(x[0] in aa for x in ep):continue
            for order in itertools.permutations(aa):
                neighbors={};sig=[]
                for a in order:
                    for i in range(3):
                        b=v.wires.get((a,i))
                        if b is None:sig.append(('free',));continue
                        x,port=b
                        if x in aa:sig.append(('internal',order.index(x),port));continue
                        if x not in neighbors:neighbors[x]=len(neighbors)
                        sig.append((v.agents[x],port,neighbors[x]))
                yield tuple(sig),match_of(order,(p,q)),(j,order,(k,l))


def survey():
    cores=json.load(open('g136_cores.json'))['rows'];rr=json.load(open('g140_reorder.json'))['rows'];groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)));sources={};stats=Counter()
    for core in cores:
        sources[(core['id'],-1)]=core['core']
    for r in rr:sources[(r['parent'],r['trial'])]=r['witness']
    for (pid,trial),w in sources.items():
        for sig,m,c in placements(w):
            groups[sig][pid][m].append((trial,*c));stats[pid]+=1
    matched=[];ambiguous=0
    for sig,by in groups.items():
        for a,b in itertools.combinations(by,2):
            if len(by[a])==len(by[b])==1 and set(by[a])!=set(by[b]):
                ma,mb=next(iter(by[a])),next(iter(by[b]));matched.append(dict(signature=sig,parents=[a,b],matchings=[ma,mb],placements=[by[a][ma],by[b][mb]],counts=[len(by[a][ma]),len(by[b][mb])]))
            elif set(by[a])!=set(by[b]):ambiguous+=1
    matched.sort(key=lambda r:-min(r['counts']));print('survey',dict(stats),len(groups),'matched',len(matched),'ambiguous',ambiguous,flush=True)
    return dict(placement_incidences=dict(stats),local_signatures=len(groups),matched=matched,ambiguous=ambiguous),sources



def build(core,w,placement,choice,assignment):
    trial,j,order,ks=placement;states,tr,kinds,*_=template(w);parent=states[j];assert all(parent.agents[a]=='delta' for a in order);assert all(tr[k] not in parent.active_pairs() for k in ks)
    d,g=choice['branches'];m=match_of(tuple(order),[tr[k] for k in ks]);actual={frozenset(assignment[i] for i in p) for p in m};bit='delta' if actual=={frozenset((0,2)),frozenset((1,3))} else 'gamma';assert actual==({frozenset((0,2)),frozenset((1,3))} if bit=='delta' else {frozenset((0,3)),frozenset((1,2))});branch=d if bit=='delta' else g
    u=clone(d['initial']);sel=d['selector'];f=[u.wires[(x,i)] for x in sel for i in (1,2)]
    for x,y in wirelist(u):
        if x[0] in sel or y[0] in sel:cut(u,x,y)
    for x in sel:del u.agents[x]
    rids=set(u.agents);sig=[sorted(u.agents.items()),wirelist(u),f];pm={x:u.new_agent(s) for x,s in sorted(parent.agents.items())}
    for (x,i),(y,l) in wirelist(parent):u.connect((pm[x],i),(pm[y],l))
    rs=[[u.new_agent('delta') for _ in range(2)] for a in order];rel={a:r for a,r in zip(order,rs)}
    for a,rr in zip(order,rs):
        for i,r in enumerate(rr,1):
            x=(pm[a],i);b=u.wires[x];cut(u,x,b);u.connect(x,(r,0));u.connect((r,1),b)
    for i,r in enumerate(rs):u.connect((r[0],2),f[assignment[i]])
    for a,b in ((0,1),(2,3)):u.connect((rs[a][1],2),(rs[b][1],2))
    root=clone(u);u.validate();assert len(components(root))==1;pv=clone(parent);seq=[];rules=[];pops=[len(u.agents)];signal_indices=[]
    def step(q):
        q=tuple(sorted(q));seq.append(q);rules.append(u.rewrite(*q));pops.append(len(u.agents))
    for k in range(j,ks[-1]+1):
        q=tr[k];p=tuple(sorted(pm[x] for x in q));n=u.next_id;t=pv.next_id;step(p);pv.rewrite(*q);pm.update(zip(range(t,pv.next_id),range(n,u.next_id)))
        if k in ks:
            signal_indices.append(len(seq)-1)
            for i in range(2):step([rel[a][i] for a in q])
    rv=clone(d['initial']);rv.agents[sel[0]]=bit;rv.agents[sel[1]]=bit;rv.rewrite(*sel)
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|rv.agents);assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|rv.wires)
    ren={a:a for a in rids};newborns=[]
    for q in d['sequence'][:3]:
        n=u.next_id;t=rv.next_id;step([ren[x] for x in q]);rv.rewrite(*q);ren.update(zip(range(t,rv.next_id),range(n,u.next_id)));newborns.extend(range(n,u.next_id))
    target=clone(branch['output']);assert rv.agents==target.agents and rv.wires==target.wires
    assert u.agents==({pm[x]:s for x,s in pv.agents.items()}|{ren[x]:s for x,s in target.agents.items()});assert u.wires==({(pm[x],i):(pm[y],l) for (x,i),(y,l) in pv.wires.items()}|{(ren[x],i):(ren[y],l) for (x,i),(y,l) in target.wires.items()});assert len(components(u))==3
    z=clone(pv)
    for q in tr[ks[-1]+1:]:z.rewrite(*q)
    assert mapped(clone(w['initial']),z,{int(x):y for x,y in w['mapping'].items()})
    ub=core['maximum']+branch['output_bound'];return dict(parent=core['id'],source_trial=trial,start_phase=j,tap_phases=ks,tap_order=order,matching=m,assignment=assignment,output_symbol=bit,initial=root.state(),sequence=seq,rules=rules,populations=pops,output=u.state(),resource_signature=sig,relays=rs,signal_indices=signal_indices,parent_boundary_verified=True,daughter_ceiling=branch['recurrent_product_ceiling'],parent_ceiling=core['maximum'],output_bound=ub,root_upper_bound=ub+2*sum(x!='gamma-delta' for x in rules),newborns=sorted(set(newborns)&set(u.agents)))


def realize():
    z,s=survey();cores={r['id']:r for r in json.load(open('g136_cores.json'))['rows']};rng=random.Random(141002);choice=json.load(open('g137_selector.json'))['rows'][1];rows=[]
    # 24 order-label variants of a single physical matched placement pair; use one.
    match=z['matched'][0];ma,mb=[{frozenset(p) for p in m} for m in match['matchings']]
    ass=next(x for x in itertools.permutations(range(4)) if {frozenset(x[i] for i in p) for p in ma}=={frozenset((0,2)),frozenset((1,3))} and {frozenset(x[i] for i in p) for p in mb}=={frozenset((0,3)),frozenset((1,2))})
    for pid,ps in zip(match['parents'],match['placements']):
        p=ps[0];r=build(cores[pid],s[(pid,p[0])],p,choice,ass);r['trials']=[delayed(r,rng,k,256) for k in (0,16,64,128,256,512,1024)];rows.append(r);print(pid,r['output_symbol'],r['signal_indices'],r['root_upper_bound'],flush=True)
        # Block each relay principal separately. No blocked relay can ever be consumed.
        blocks=[]
        for rr in r['relays']:
            for a in rr:
                u=clone(r['initial']);p=(a,0);cut(u,p,u.wires[p]);n=0
                for _ in range(256):
                    opts=u.active_pairs()
                    if not opts:break
                    assert all(a not in q for q in opts);u.rewrite(*rng.choice(opts));n+=1;assert a in u.agents and p not in u.wires and len(u.agents)<=r['root_upper_bound']
                blocks.append(dict(relay=a,steps=n,blocked=True))
        r['blocks']=blocks
    assert rows[0]['resource_signature']==rows[1]['resource_signature'];assert rows[0]['assignment']==rows[1]['assignment'];assert rows[0]['daughter_ceiling']!=rows[1]['daughter_ceiling'];z['realized']=rows;return z

def local():
    from genesis_kernel import Universe
    from g138_check import ideals
    rows=[]
    for m in (((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))):
        for ass in itertools.permutations(range(4)):
            u=Universe(capacity=100,fuel=100);a=[u.new_agent('delta') for _ in range(4)];e=[[(u.new_agent('epsilon'),0) for _ in range(2)] for _ in a];f=[(u.new_agent('epsilon'),0) for _ in a];rs=[[u.new_agent('delta') for _ in range(2)] for _ in a]
            for i,j in m:u.connect((a[i],0),(a[j],0))
            for k in range(4):
                for i,r in enumerate(rs[k],1):u.connect((a[k],i),(r,0));u.connect((r,1),e[k][i-1])
                u.connect((rs[k][0],2),f[ass[k]])
            for i,j in ((0,1),(2,3)):u.connect((rs[i][1],2),(rs[j][1],2))
            initial=u.state();seq=[]
            for i,j in m:
                for q in [(a[i],a[j]),(rs[i][0],rs[j][0]),(rs[i][1],rs[j][1])]:u.rewrite(*q);seq.append(q)
            expected={frozenset((f[ass[i]],f[ass[j]])) for i,j in m}|{frozenset((e[i][p],e[j][p])) for i,j in m for p in (0,1)}
            assert {frozenset(w) for w in wirelist(u)}==expected and len(u.agents)==12
            z=ideals(dict(initial=initial,sequence=seq));assert z['linear_extensions']==80 and z['ideals']==25
            rows.append(dict(matching=m,assignment=ass,**z))
    return rows

if __name__=='__main__':
    z=realize();z['local']=local();json.dump(z,open('g141_match.json','w'),indent=2)
