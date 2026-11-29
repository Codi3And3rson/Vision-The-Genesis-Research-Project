from g123_routing import *

def experiment():
    rows=[];stats=Counter()
    for i,r in enumerate(read('g123_search.json')['rows']):
        if 'plain' not in r:continue
        c=r['plain']['witness'];u=clone(c['initial']);m={int(a):b for a,b in c['mapping'].items()};t=fixed_transducer(u,c['trace'],m);g=phase_graph(t);w=t['weights'];z=exact(g,w);assert z['gain']==sum(x for x in w if x>0);assert sorted(z['ideal'])==[j for j,x in enumerate(w) if x>0];rep=repeat_fixed(c,32);assert rep['growth_steps']==32
        stats['witnesses']+=1;stats['periods']+=rep['periods'];stats['rewrites']+=rep['rewrites'];stats['growth_rewrites']+=rep['growth_steps'];stats['maximum_recurrent_peak']=max(stats['maximum_recurrent_peak'],rep['peak']);rows.append(dict(index=i,phases=len(w),initial_population=len(u.agents),gain=z['gain'],replay=rep))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g123_replay.json',r);print(r['stats'])
