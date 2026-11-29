"""Probe pre-existing parent agents before their signal event becomes enabled."""
from g139_coupling import *
def build_future(parent,pgate,choice,core,pretrace):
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
    pops=[len(u.agents)];comps=[len(components(u))];seq=[];rules=[];pv=clone(parent);assert pgate not in pv.active_pairs()
    for q in pretrace:
        q=tuple(q);assert pgate not in pv.active_pairs() or q!=pgate
        pp=tuple(sorted(pm[a] for a in q));n=u.next_id;m=pv.next_id;assert pp in u.active_pairs();rule=u.rewrite(*pp);assert pv.rewrite(*q)==rule;pm.update(zip(range(m,pv.next_id),range(n,u.next_id)));seq.append(pp);rules.append(rule);pops.append(len(u.agents));comps.append(len(components(u)));assert not any(x in u.active_pairs() for x in gs)
    assert pgate in pv.active_pairs() and p in u.active_pairs();seq.extend([p,*gs])
    for q in [p,*gs]:rules.append(u.rewrite(*q));pops.append(len(u.agents));comps.append(len(components(u)))
    # Exact independent comparison: parent's actual native event and resource's old selector.
    pv.rewrite(*pgate);rv=clone(d['initial']);rv.agents[sel[0]]=sp;rv.agents[sel[1]]=sp;rv.rewrite(*sel)
    assert u.agents==({pm[a]:s for a,s in pv.agents.items()}|rv.agents)
    assert u.wires==({(pm[a],i):(pm[b],j) for (a,i),(b,j) in pv.wires.items()}|rv.wires)
    assert len(components(u))==2
    ren={a:a for a in resource_ids};births=[]
    for q in d['sequence'][:3]:
        pp=tuple(sorted(ren[a] for a in q));seq.append(pp);n=u.next_id;m=rv.next_id;rules.append(u.rewrite(*pp));rv.rewrite(*q);pops.append(len(u.agents));comps.append(len(components(u)));ren.update(zip(range(m,rv.next_id),range(n,u.next_id)));births.extend(range(n,u.next_id))
    target=clone(branch['output']);assert rv.agents==target.agents and rv.wires==target.wires
    assert u.agents==({pm[a]:s for a,s in pv.agents.items()}|{ren[a]:s for a,s in target.agents.items()});assert u.wires==({(pm[a],i):(pm[b],j) for (a,i),(b,j) in pv.wires.items()}|{(ren[a],i):(ren[b],j) for (a,i),(b,j) in target.wires.items()});assert len(components(u))==3
    parent_ids={pm[a] for a in pv.agents};out_ids=set(u.agents)-parent_ids;assert not parent_ids&set(births)
    upper=core['maximum']+branch['output_bound'];return dict(parent_id=core['id'],symbol=sp,variant=choice['variant'],parent_state=parent.state(),parent_gate=pgate,parent_mapping=pm,parent_after=pv.state(),resource_signature=resource_signature,initial=root.state(),sequence=seq,rules=rules,populations=pops,components=comps,relays=rs,relay_pairs=gs,parent_consumed=p,output=u.state(),parent_output_ids=sorted(parent_ids),daughter_output_ids=sorted(out_ids),daughter_newborns=sorted(out_ids&set(births)),output_bound=upper,root_upper_bound=upper+2*sum(q!="gamma-delta" for q in rules),prefix_count=len(pretrace),parent_ceiling=core['maximum'],daughter_product_ceiling=branch['recurrent_product_ceiling'])


def run():
    rng=random.Random(139003);out=[];core_rows=json.load(open('g136_cores.json'))['rows'];choice=json.load(open('g137_selector.json'))['rows'][1]
    for core in core_rows:
        u=clone(core['core']['initial']);states=[];trace=core['core']['trace']
        for k,p in enumerate(trace):
            p=tuple(p);sp=u.agents[p[0]]
            if sp==u.agents[p[1]] and ends(u,p):
                earlier=[j for j,v in enumerate(states) if set(p)<=set(v.agents) and ends(v,p) and p not in v.active_pairs()]
                if earlier:
                    j=earlier[0];r=build_future(states[j],p,choice,core,trace[j:k]);r['start_phase']=j;r['signal_phase']=k
                    v=clone(r['parent_after']);z=clone(core['core']['initial'])
                    for q in trace[k+1:]:v.rewrite(*q)
                    assert mapped(z,v,{int(a):b for a,b in core['core']['mapping'].items()});r['parent_boundary_verified']=True
                    r['trials']=[delayed(r,rng,d,128) for d in (0,64,128)];out.append(r);print(core['id'],sp,j,k,flush=True)
            states.append(clone(u));u.rewrite(*p)
    return dict(rows=out)
if __name__=='__main__':
    z=run();json.dump(z,open('g139_future.json','w'));print('done',len(z['rows']),flush=True)
