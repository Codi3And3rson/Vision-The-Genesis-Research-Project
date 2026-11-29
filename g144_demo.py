"""Standard-library reproduction of all three conditional branches and third recurrent maximum."""
import json,random
from g144_verify import replay
from g144_conditional import clone,native_completion,module,same
from g134_demo import reference,attain

def main():
    b=json.load(open('g144_branches.json'));z=json.load(open('g144_conditional.json'));out=[]
    for i in range(3):
        r=next(r for r in z['rows'] if r['parent']=='264' and r['branch']==i and r['guard']);checks=replay(r)['native_replay_checks'];u=clone(r['output']);rng=random.Random(144+i);peak=len(u.agents)
        for _ in range(2048):
            u.rewrite(*rng.choice(u.active_pairs()));peak=max(peak,len(u.agents));assert peak<=r['bound']
        out.append(dict(branch=i,guard=r['kind'],checks=checks,root_bound=r['bound'],random_steps=2048,random_peak=peak))
    c=b['third']['certificate'];a=b['third']['audit'];u=clone(c['initial'])
    for q in c['prefix']:u.rewrite(*q)
    assert same(u,clone(c['entry']));w=dict(initial=c['entry'],trace=c['trace'],mapping=c['mapping']);s=dict(witness=w,initial_population=len(u.agents),maximum_population=c['maximum'],attainment_sequence=a['maximum_attainment']);events,peak=reference(s,max(32,max(k for k,j in s['attainment_sequence'])+1));n=attain(s,events)
    print(json.dumps(dict(branches=out,third_prefix=len(c['prefix']),third_period=len(c['trace']),third_maximum=n,third_root_bound=a['root_upper_bound']),indent=2))
if __name__=='__main__':main()
