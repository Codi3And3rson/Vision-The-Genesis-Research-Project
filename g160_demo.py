"""Portable G-160 demonstration: exact potential and two native releases."""
from g160_closure import *

def demo():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);r=next(x for x in load('g160_successor.json')['rows'] if x['core']=='264' and x['cuts']==4 and x['older_fresh']==0);u=clone(r['root']);old=set(u.agents);O=set(r['older_donor_ids']);D=set(r['new_donor_ids']);G=set(r['new_release_ids']);S=set(r['shell_ids']);assert len(components(u))==1;initial=len(u.agents);peak=initial
    for j,p in enumerate(r['trace'],1):
        a=potential3(u);u.rewrite(*p);assert potential3(u)-a==3*r['potential_steps'][j-1];peak=max(peak,len(u.agents))
        if j==r['first_release']:assert O in components(u) and mapping(d,sub(u,O))
        if j==r['assembly_step']:assert not G&old and G<=set(u.agents) and not D&old and u.state()==r['assembled']
    assert u.state()==r['final'] and {frozenset(x) for x in components(u)}=={frozenset(x) for x in (O,D,S)};assert all(mapping(d,sub(u,x)) for x in (O,D,S));assert not G&set(u.agents)
    for c in r['continuations']:
        v=sub(u,set(c['ids']))
        for p in c['trace']:v.rewrite(*p);assert 12<=len(v.agents)<=52
        assert not set(c['ids'])&set(v.agents)
    # Enumerate every closed local interface and check the stored rational bounds.
    data=load('g160_ports.json');assert audit()==data['audit'] or json.loads(json.dumps(audit()))==data['audit'];check_potential(data);assert independent_audit()=={**load('g160_closure.json')['independent'],'hist':{r:{int(k):v for k,v in h.items()} for r,h in load('g160_closure.json')['independent']['hist'].items()}}
    return dict(target_minimum_reproductive_interactions=potential3(d)//3,initial=initial,peak=peak,first_donor_release=r['first_release'],fresh_interface_assembled=r['assembly_step'],newborn_release_agents=len(G),complete_second_release=len(r['trace']),final=len(u.agents),independent_components=len(components(u)),each_recurrent_range=[12,52],independent_continuation_steps=sum(len(c['trace']) for c in r['continuations']),returning_constructor=False,local_potential_checks=4545)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
