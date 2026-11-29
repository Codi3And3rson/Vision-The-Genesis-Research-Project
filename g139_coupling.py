"""Parent-event-controlled copy of a native annihilation pairing into resource wires.
All graph preparation is explicit; every later transition uses the founding kernel.
"""
import json,itertools,random
from collections import Counter
from genesis_kernel import Universe
from g135_identity import clone,canon
from g136_interfaces import cut,wirelist
from g136_cores import components
from g139_search import ends,pairing
from g138_signals import delayed
from g138_check import ideals
from g134_demo import mapped

def install(u,p,resource_ends):
    ep=ends(u,p);assert ep and len(set(ep+list(resource_ends)))==8
    relays=[u.new_agent('delta') for _ in range(4)]
    for (a,i),e,r,f in zip(((a,i) for a in p for i in (1,2)),ep,relays,resource_ends):
        cut(u,(a,i),e);u.connect((a,i),(r,0));u.connect((r,1),e);u.connect((r,2),f)
    u.validate();return relays,ep

def gate_pairs(sp,rs):
    return [tuple(sorted((rs[0],rs[2 if sp=='delta' else 3]))),tuple(sorted((rs[1],rs[3 if sp=='delta' else 2])))]

def local():
    rows=[]
    for sp in ('delta','gamma'):
        for perm in itertools.permutations(range(4)):
            for order in ((0,1),(1,0)):
                u=Universe(capacity=100,fuel=100);p=tuple(u.new_agent(sp) for _ in range(2));u.connect((p[0],0),(p[1],0));ep=[(u.new_agent('epsilon'),0) for _ in range(4)];f=[(u.new_agent('epsilon'),0) for _ in range(4)];f=[f[i] for i in perm]
                for a,b in zip(((a,i) for a in p for i in (1,2)),ep):u.connect(a,b)
                relays,_=install(u,p,f);assert u.active_pairs()==[p];u.rewrite(*p);gs=gate_pairs(sp,relays);assert set(u.active_pairs())==set(gs)
                for i in order:u.rewrite(*gs[i])
                got={frozenset(w) for w in wirelist(u)};assert got==pairing(sp,ep)|pairing(sp,f);rows.append(dict(species=sp,permutation=perm,order=order))
    return rows

def build(parent,pgate,choice,core):
    d,g=choice['branches'];sp=parent.agents[pgate[0]];branch=d if sp=='delta' else g
    # Start with identical resources for both choices, removing the supplied selector entirely.
    u=clone(d['initial']);sel=d['selector'];f=[u.wires[(a,i)] for a in sel for i in (1,2)]
    for a,b in wirelist(u):
        if a[0] in sel or b[0] in sel:cut(u,a,b)
    for a in sel:del u.agents[a]
    resource_ids=set(u.agents);resource_wires=wirelist(u);resource_signature=[sorted(u.agents.items()),resource_wires,f]
    pm={a:u.new_agent(s) for a,s in sorted(parent.agents.items())}
    for (a,i),(b,j) in wirelist(parent):u.connect((pm[a],i),(pm[b],j))
    p=tuple(sorted(pm[a] for a in pgate));rs,ep=install(u,p,f);root=clone(u);assert len(components(root))==1
    gs=gate_pairs(sp,rs);assert not any(q in root.active_pairs() for q in gs)
    pops=[len(u.agents)];comps=[len(components(u))];seq=[p,*gs];rules=[]
    for q in seq:rules.append(u.rewrite(*q));pops.append(len(u.agents));comps.append(len(components(u)))
    # Exact independent comparison: parent's actual native event and resource's old selector.
    pv=clone(parent);pv.rewrite(*pgate);rv=clone(d['initial']);rv.agents[sel[0]]=sp;rv.agents[sel[1]]=sp;rv.rewrite(*sel)
    assert u.agents==({pm[a]:s for a,s in pv.agents.items()}|rv.agents)
    assert u.wires==({(pm[a],i):(pm[b],j) for (a,i),(b,j) in pv.wires.items()}|rv.wires)
    assert len(components(u))==2
    ren={a:a for a in resource_ids};births=[]
    for q in d['sequence'][:3]:
        pp=tuple(sorted(ren[a] for a in q));seq.append(pp);n=u.next_id;m=rv.next_id;rules.append(u.rewrite(*pp));rv.rewrite(*q);pops.append(len(u.agents));comps.append(len(components(u)));ren.update(zip(range(m,rv.next_id),range(n,u.next_id)));births.extend(range(n,u.next_id))
    target=clone(branch['output']);assert rv.agents==target.agents and rv.wires==target.wires
    assert u.agents==({pm[a]:s for a,s in pv.agents.items()}|{ren[a]:s for a,s in target.agents.items()});assert u.wires==({(pm[a],i):(pm[b],j) for (a,i),(b,j) in pv.wires.items()}|{(ren[a],i):(ren[b],j) for (a,i),(b,j) in target.wires.items()});assert len(components(u))==3
    parent_ids={pm[a] for a in pv.agents};out_ids=set(u.agents)-parent_ids;assert not parent_ids&set(births)
    upper=core['maximum']+branch['output_bound'];return dict(parent_id=core['id'],symbol=sp,variant=choice['variant'],parent_state=parent.state(),parent_gate=pgate,parent_mapping=pm,parent_after=pv.state(),resource_signature=resource_signature,initial=root.state(),sequence=seq,rules=rules,populations=pops,components=comps,relays=rs,relay_pairs=gs,parent_consumed=p,output=u.state(),parent_output_ids=sorted(parent_ids),daughter_output_ids=sorted(out_ids),daughter_newborns=sorted(out_ids&set(births)),output_bound=upper,root_upper_bound=upper+10,parent_ceiling=core['maximum'],daughter_product_ceiling=branch['recurrent_product_ceiling'])

def block(r,rng):
    u=clone(r['initial']);a,b=r['parent_consumed'];cut(u,(a,0),(b,0));rs=r['relays'];steps=0;peak=len(u.agents)
    for _ in range(256):
        ps=u.active_pairs()
        if not ps:break
        assert all(not set(p)&set([a,b,*rs]) for p in ps);u.rewrite(*rng.choice(ps));steps+=1;peak=max(peak,len(u.agents));assert len(u.agents)<=r['root_upper_bound']
    assert all(x in u.agents for x in [a,b,*rs]);assert all((x,0) in u.wires for x in rs);return dict(steps=steps,terminal=not u.active_pairs(),peak=peak,blocked_relays=len(rs))

def run():
    rng=random.Random(139002);cores=json.load(open('g136_cores.json'))['rows'];choices=json.load(open('g137_selector.json'))['rows'];out=[];catalog=[]
    for core in cores:
        v=clone(core['core']['initial']);options={'gamma':[],'delta':[]}
        for k,p in enumerate(core['core']['trace']):
            p=tuple(p);sp=v.agents[p[0]]
            if sp==v.agents[p[1]] and ends(v,p):options[sp].append((k,v.state(),p))
            v.rewrite(*p)
        assert all(options.values());catalog.append(dict(parent=core['id'],counts={sp:len(z) for sp,z in options.items()}))
        for sp,opts in options.items():
            for k,st,p in [opts[0],opts[-1]] if len(opts)>1 else opts:
                for choice in choices:
                    r=build(clone(st),p,choice,core);r['phase']=k;r['construction_ideals']=ideals(r);r['trials']=[delayed(r,rng,d,128) for d in (0,32,128,256)];r['block']=block(r,rng)
                    # Verify parent continuation alone returns to the original exact boundary.
                    v=clone(r['parent_after']);z=clone(core['core']['initial']);
                    for q in core['core']['trace'][k+1:]:v.rewrite(*q)
                    m={int(a):b for a,b in core['core']['mapping'].items()};assert mapped(z,v,m);r['parent_boundary_verified']=True
                    out.append(r)
                print(core['id'],sp,k,len(out),flush=True)
    for ch in choices:
        z=[r for r in out if r['variant']==ch['variant']];assert all(r['resource_signature']==z[0]['resource_signature'] for r in z)
        for c in cores:
            zz=[r for r in z if r['parent_id']==c['id']];assert {r['symbol'] for r in zz}=={'gamma','delta'};assert len({r['daughter_product_ceiling'] for r in zz})==2
    return dict(local=local(),catalog=catalog,rows=out)
if __name__=='__main__':
    z=run();json.dump(z,open('g139_coupling.json','w'));print('done',len(z['rows']),flush=True)
