"""Independent native lifting and growth certification of the three exact periods."""
from g115_period import *
from g115_species import color

def prefix(initial,target,limit=256):
    u=clone(initial);nodes=[u.state()];parents=[None];keys={canon(u):0};k=canon(target);n=len(u.agents);i=0
    while i<len(nodes) and i<limit and k not in keys:
        v=clone(nodes[i])
        for p in v.active_pairs():
            w=clone(v);w.rewrite(*p)
            if passive(w)[0] or free(w)!=free(u) or abs(len(w.agents)-n)>8:continue
            key=canon(w)
            if key not in keys:keys[key]=len(nodes);nodes.append(w.state());parents.append((i,p))
        i+=1
    assert k in keys
    j=keys[k];out=[]
    while parents[j] is not None:
        a,p=parents[j];out.append(dict(initial=nodes[a],pair=p,terminal=nodes[j]));j=a
    out.reverse();v=clone(initial)
    for edge in out:
        m=correspondence(clone(edge['initial']),v);assert m is not None;v.rewrite(*(m[x] for x in edge['pair']));assert not passive(v)[0] and correspondence(v,clone(edge['terminal'])) is not None
    assert correspondence(v,target) is not None
    return out

def experiment():
    c=Counter();rows=[];allkeys=set()
    for i,r in enumerate(read('g115_seed.json')['rows']):
        cl=r['closure']
        if cl['status']!='cycle':continue
        es=cl['witness'];u=clone(es[0]['initial']);keys={canon(clone(e['initial'])) for e in es};assert len(es)==len(keys)==4 and not keys&allkeys and all(len(k)==1 for k in keys);allkeys|=keys
        pre=prefix(clone(r['initial']),u);c['prefix_steps']+=len(pre)
        v=clone(u);records=[];peak=len(v.agents);pops=[peak];counts=Counter();boundary_checks=0;F=free(v)
        for period in range(256):
            initial_pairs=set(v.active_pairs());consumed=set()
            for j,e in enumerate(es):
                rep=clone(e['initial']);m=correspondence(rep,v);assert m is not None and verify_mapping(rep,v,m)
                p=tuple(sorted(m[x] for x in e['pair']));counts[color(v,p)]+=1;consumed.add(p);before=v.state();v.rewrite(*p);assert not passive(v)[0] and free(v)==F
                nxt=clone(es[(j+1)%len(es)]['initial']);back=correspondence(v,nxt);assert back is not None and verify_mapping(v,nxt,back);peak=max(peak,len(v.agents));c['native_steps']+=1
                if period==0:records.append(dict(initial=before,pair=p,terminal=v.state(),next_mapping=back));pops.append(len(v.agents))
            assert initial_pairs<=consumed and correspondence(v,u) is not None;boundary_checks+=len(initial_pairs)
        assert counts=={0:512,1:256,2:256} and peak==16 and pops==[14,16,14,16,14]
        c['periods']+=256;c['boundary_pair_consumptions']+=boundary_checks;c['cycles']+=1
        # An alternative schedule directly from the cycle, not merely from its ancestor.
        g=clone(u);cy=mixed_cycle(g);assert cy;start_cycle=cy;growth=[]
        for _ in range(64):
            n=len(g.agents);cy,p=cycle_step(g,cy);assert len(g.agents)==n+2;growth.append(dict(pair=p,population=len(g.agents),cycle=cy));c['growth_steps']+=1
        rows.append(dict(source_index=i,source=r['initial'],prefix=pre,initial=u.state(),period=records,populations=pops,periods=256,terminal=v.state(),peak=peak,consumed_boundary_pairs=boundary_checks,initial_growth_cycle=start_cycle,growth=growth,growth_terminal=g.state(),unrestricted_status=cl['unrestricted']['status']))
    assert len(rows)==3
    return dict(stats=dict(c),rows=rows)
if __name__=='__main__':
    r=experiment();write('g115_certificates.json',r);print(r['stats'],flush=True)
