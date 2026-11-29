"""Independent native matching enumeration for small prescribed lifetimes.
No SMT formula or symbolic splice semantics used in this cross-check.
"""
from g121_slots import *

def partial(ps):
    if not ps:yield [];return
    x=ps[0]
    if x[1]!=0:
        for tail in partial(ps[1:]):yield tail
    for i,y in enumerate(ps[1:],1):
        for tail in partial(ps[1:i]+ps[i+1:]):yield [(x,y)]+tail

def native_enum(st,events,mapping):
    ag=st[0];a,b=events[0][0];active=((a,0),(b,0));rem=[p for p in ports(ag) if p not in active];c=Counter();solutions=[]
    for edges in partial(rem):
        u=Universe(capacity=8192,fuel=1000000);u.agents=ag.copy();u.next_id=max(ag)+1
        for x,y in [active]+edges:u.connect(x,y)
        c['initial_matchings']+=1;v=clone(u);clean=not mixed_cycle(u)
        for p,birth in events:
            if tuple(sorted(p)) not in v.active_pairs():break
            v.rewrite(*p);c['native_rewrites']+=1;assert not (set(birth)-set(v.agents));clean=clean and not mixed_cycle(v)
        else:
            c['legal_traces']+=1
            if verify_mapping(u,v,mapping):
                c['periodic']+=1;c['cyclefree']+=clean;solutions.append(u.state())
    return dict(stats=dict(c),solutions=solutions)

def experiment():
    rows=read('g121_slots.json')['rows'];sel=[];stats=Counter();out=[]
    # Include both satisfiable and unsatisfiable templates across sizes and order families.
    for order in (['M','M','G','D'],['M','M','D','G'],['M','G','M','D']):
        for n in (2,3,4):
            for s in ('sat','unsat'):
                ix=[i for i,r in enumerate(rows) if r['order']==order and r['population'][0]==n and r['unrestricted']==s]
                if ix:sel.extend(sorted({ix[0],ix[len(ix)//2],ix[-1]}))
    for i in sorted(set(sel)):
        r=rows[i];st,ev,m=template(tuple(r['order']),r['g'],r['d']);z=native_enum(st,ev,m);assert bool(z['stats'].get('periodic'))==(r['unrestricted']=='sat');assert not z['stats'].get('cyclefree',0);stats.update(z['stats']);stats['templates']+=1;stats['sat_templates']+=bool(z['stats'].get('periodic'));out.append(dict(index=i,**z))
    return dict(stats=dict(stats),rows=out)
if __name__=='__main__':
    r=experiment();write('g121_brute.json',r);print(r['stats'],flush=True)
