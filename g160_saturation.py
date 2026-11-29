"""Equality-case constraints and native saturated donor release controls."""
from g160_closure import *
from g143_guard import insert

def cls(u,p):return CL[TYPES.index((u.agents[p[0]],p[1]))]
def audit_saturated():
    c=collections.Counter()
    for rule,u in fixtures():
        a=potential3(u);before=clone(u);u.rewrite(1,2);delta=potential3(u)-a
        if rule=='gamma-delta' or delta!=3:continue
        c['saturated_fixtures']+=1
        aux=[(x,i) for x in (1,2) for i in (1,2)];ends=[before.wires[p] for p in aux]
        assert all(e[0] not in (1,2) and cls(before,e)!=cls(before,p) for e,p in zip(ends,aux));assert len(set(ends))==4
        assert all(cls(u,e)==cls(u,u.wires[e]) for e in ends)
        # For any protected donor selection among exterior agents, newly
        # created wire either joins two protected ports, or is a same-class lock.
        for k in range(1,5):
            for O in itertools.combinations([x[0] for x in ends],k):
                O=set(O)
                for e in ends:
                    if e[0] not in O:continue
                    mate=u.wires[e];c['protected_endpoint_checks']+=1
                    if mate[0] in O:c['direct_closure']+=1
                    else:
                        assert cls(u,e)==cls(u,mate);c['same_class_lock']+=1
        c['opposite_class_boundary_checks']+=4
    return dict(c)

def controls():
    cores=load('g136_cores.json')['rows'];d=clone(cores[2]['min_state']);rows=[];counts=collections.Counter()
    for r in cores:
        q=clone(r['min_state']);v,(Q,O)=product(q,d);ws=[w for w in wires(v) if w[0][0] in Q and cls(v,w[0])==cls(v,w[1])];es=[w for w in wires(v) if w[0][0] in O and cls(v,w[0])==cls(v,w[1])]
        for w,e in itertools.product(ws,es):
            if cls(v,w[0])!=cls(v,e[0]):continue
            k='direct_delta' if cls(v,w[0])==0 else 'direct_gamma'
            for f in (False,True):
                u=clone(v);g=insert(u,w,e[::-1] if f else e,k);root=u.state();assert len(components(u))==1;p=tuple(g['ids']);before=potential3(u);assert u.rewrite(*p)==k.removeprefix('direct_')+'-'+k.removeprefix('direct_');assert potential3(u)-before==3;assert same(u,v);counts[k]+=1
                rows.append(dict(core=r['id'],kind=k,root=root,trace=[p],final=u.state(),donor_ids=sorted(O),potential_gain=1))
    return dict(stats=dict(counts),rows=rows)
if __name__=='__main__':
    z=dict(local=audit_saturated(),controls=controls());save('g160_saturation.json',z);print(z['local'],z['controls']['stats'])
