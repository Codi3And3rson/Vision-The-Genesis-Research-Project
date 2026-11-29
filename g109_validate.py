"""Independent native replay and boundary matrix validation."""
from g109_boundary import *
from g106_macro import read,write
from g106_flow import cycle_step,cycle_check
from g109_scaling import single,double
import random


def survey(n,stride=1,offset=0):
    c=Counter();rng=random.Random(109+n)
    for row in read(f'g109_survey_{n}.json')['rows'][offset::stride]:
        u=clone(row['initial']);v=clone(u);ps=mixed_pairs(v)
        while ps:v.rewrite(*rng.choice(ps));c['initial_mixed']+=1;ps=mixed_pairs(v)
        assert canon(v)==canon(clone(row['normalized']));v=clone(row['normalized']);i=0;first=True
        while i<len(row['path']):
            p=tuple(row['path'][i]);assert p in v.active_pairs() and not mixed_pairs(v);opts=v.active_pairs() if first else [p];first=False
            for q in opts:
                r=verify(v,q);m=matrix_audit(v,q,r);c['predictions']+=1
                if m is not None:
                    c['matrix_cases']+=1;c['matrix_updates']+=m['updates'];c['matrix_entries']+=m['entries'];c['matrix_cycle']+=m['cycle'];c['two_formula']+=m['two_formula'];c['positive_cross']+=m['cross']>0;c['max_cross']=max(c['max_cross'],m['cross'])
                else:c['frozen_matrix_excluded']+=1
            r=verify(v,p);v.rewrite(*p);i+=1;c['prefix_ann']+=1
            if r['status']=='flow_growth':assert i==len(row['path']);break
            for q in row['path'][i:i+r['cost']]:assert v.rewrite(*q)=='gamma-delta';c['prefix_mixed']+=1
            i+=r['cost'];assert canon(v)==canon(clone(r['normal']))
        assert v.agents==clone(row['terminal']).agents and v.wires==clone(row['terminal']).wires
        if row['status']=='terminal':assert not v.active_pairs()
        elif row['status']=='flow_growth':
            cy=mixed_cycle(v);assert cy;N=len(v.agents)
            for _ in range(8):cy,_=cycle_step(v,cy);c['growth_steps']+=1
            assert len(v.agents)==N+16
        else:raise AssertionError(row['status'])
        c['records']+=1;c[row['status']]+=1
    return dict(c)

if __name__=='__main__':
    import sys
    n=int(sys.argv[1]);r=survey(n);write(f'g109_validation_{n}.json',r);print(r,flush=True)
