"""Independent annihilation-first saturation and cycle reachability controls."""
from g108_validate import *

def experiment():
    c=Counter();rows=[];maxpeak=0
    for n in (6,8,10,12,16,24):
        for i,r in enumerate(read(f'g108_dag_{n}.json')['rows']):
            u=clone(r['initial']);a=saturate(u,first=1,pop=512);assert a['status']==r['status'],(n,i,a['status'],r['status'])
            v=clone(u)
            for p in a['pairs']:v.rewrite(*p);c['rewrites']+=1
            assert v.agents==clone(a['terminal']).agents and v.wires==clone(a['terminal']).wires
            if a['status']=='terminal':
                assert not v.active_pairs() and canon(v)==canon(clone(r['terminal'])) and len(a['pairs'])==len(r['pairs']);c['normal_forms']+=1
            else:
                cy=[(tuple(p),tuple(q)) for p,q in a['cycle']];cycle_check(v,cy);c['flow_certificates']+=1
                for _ in range(4):cy,_=cycle_step(v,cy);c['growth_rewrites']+=1
            c['graphs']+=1;c['smaller_peak']+=a['peak']<r['peak'];c['larger_peak']+=a['peak']>r['peak'];c['same_peak']+=a['peak']==r['peak'];maxpeak=max(maxpeak,a['peak'])
            if n<=10 and (i%37==0 or r['status']=='flow_growth' and i%19==0):
                b=dual(u,limit=4000,pop=512)
                assert b['status']==r['status'],(n,i,b,r['status']);c['dual_graphs']+=1;c['dual_'+b['status']]+=1;c['dual_states']+=b['stats']['states'];c['dual_edges']+=b['stats'].get('edges',0)
                rows.append(dict(n=n,index=i,dual=b))
    return dict(stats=dict(c),max_peak=maxpeak,rows=rows)
if __name__=='__main__':
    r=experiment();write('g108_reverse_order.json',r);print(r['stats'],r['max_peak'],flush=True)
