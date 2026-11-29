"""All-older daughter bypass. Remove the protected daughter and pair external
strand ends by its final old-old edges. At each boundary the projection
commutes with the original trace, so the smaller precursor can execute it.
"""
from g158_donation import *

def bypass(u,O,D):
    O=set(O);assert set(D.agents)==O and O<=set(u.agents)
    v=sub(u,set(u.agents)-O);v.next_id=u.next_id;v.capacity=u.capacity;v.fuel=u.fuel;v.tick=u.tick
    assert len(D.wires)==3*len(O)
    for x,y in wires(D):
        a,b=u.wires[x],u.wires[y]
        if a[0] in O or b[0] in O:assert a==y and b==x
        else:v.connect(a,b)
    v.validate();return v

def verify_case(row):
    root=clone(row['root']);final=clone(row['final']);O=set(row['donor_ids']);assert O==set(row['daughter_ids']);D=sub(final,O);u=clone(root);v=bypass(u,O,D);small=v.state();checks=0;delta=collections.Counter();peak=len(v.agents)
    for p in row['trace']:
        assert set(p).isdisjoint(O) and tuple(sorted(p)) in v.active_pairs();n=u.next_id;assert n==v.next_id
        r=u.rewrite(*p);assert v.rewrite(*p)==r;delta[r]+=1
        assert v.state()==bypass(u,O,D).state();checks+=1;peak=max(peak,len(v.agents))
    assert same(v,sub(final,set(row['parent_ids'])));assert len(v.agents)==len(final.agents)-len(O)
    return dict(parent=row['parent'],initial=root.state(),daughter=D.state(),donor_ids=sorted(O),smaller=small,trace=row['trace'],final=v.state(),checks=checks,small_initial=len(small['agents']),root_initial=len(root.agents),small_final=len(v.agents),peak=peak,rules=dict(delta))

def run():
    rows=[verify_case(r) for r in load('g158_donation.json')['rows'] if r['old']==12];stats=collections.Counter()
    for r in rows:stats['trials']+=1;stats['exact_bypass_checks']+=r['checks'];stats['initial_agents_removed']+=r['root_initial']-r['small_initial']
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':dump('g158_bypass.json',run());print(load('g158_bypass.json')['stats'])
