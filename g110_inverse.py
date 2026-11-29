"""Reverse recovery of actual critical periods and alternate annihilation predecessors."""
from g110_audit import *
from g082_inverse import inverse_comm
from g101_invariant import ann_complete,freeports
from g064_recurrence import rooted

def experiment():
    rs=rows();sel=[]
    for n in (6,8):
        for j in (0,1,2):
            group=[r for r in rs if len(clone(r['initial']).agents)==n and r['j']==j];sel+=group[::max(1,len(group)//4)][:4]
    stats=Counter();out=[];seen=set()
    for r in sel:
        u=clone(r['initial']);states=[u.state()];v=clone(u)
        for p in r['pairs']:v.rewrite(*p);states.append(v.state())
        for i in range(len(states)-1,1,-1):
            t=clone(states[i]);key=canon(clone(states[i-1]));found=False
            for p,q in inverse_comm(t):
                stats['inverse_comm_candidates']+=1
                if canon(p)==key:
                    p=clone(p);p.rewrite(*q);assert canon(p)==canon(t);found=True;break
            assert found;stats['recovered_commutations']+=1
        t=clone(states[1]);key=canon(u);found=False
        for p,q,mode in ann_complete(t):
            stats['inverse_ann_candidates']+=1
            p=clone(p)
            if mixed_pairs(p) or frozen(p)[0] or not p.agents or len(rooted(p,min(p.agents))[1])!=len(p.agents) or 0 in defect(p)[0]:continue
            v=clone(p);v.rewrite(*q)
            if canon(v)!=canon(t):continue
            k=canon(p);found|=k==key
            rr=predict(p,q);j=r['j']
            if rr['status']!='finite' or (rr['mixed_pairs'],rr['cost'],rr['delta_defects'])!=(j,2*j,1-2*j):continue
            if k in seen:continue
            seen.add(k);rr=verify(p,q);assert canon(clone(rr['normal']))==canon(clone(r['terminal']));stats['accepted']+=1
            out.append(dict(initial=p.state(),pairs=[q]+rr['pairs'],terminal=rr['normal'],j=j,source=r['initial']))
        assert found;stats['recovered_annihilations']+=1
    stats['targets']=len(sel)
    return dict(stats=dict(stats),rows=out)
if __name__=='__main__':
    r=experiment();write('g110_inverse.json',r);print(r['stats'],flush=True)
