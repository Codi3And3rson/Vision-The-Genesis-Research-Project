"""Replay G-183 certificates, optionally regenerate all experiments."""
import sys
from g183_research import *
from g183_commutation import run as commute

def demo(full=False):
    data=read('g183_results.json');refs=[r for r in read('g182_results.json')['rows'] if 'initial' in r];previous=read('g182_schedule.json')['rows'];items={x['label']:x for x in read('g174_daughters.json')['rows']};stats=collections.Counter()
    def replay(ref,z):
        u=Universe.from_state(ref['initial'])
        for p in z['trace']:u.rewrite(*p);assert not free(u)
        assert u.state()==z['final'];stats.update(native_replays=1,replay_steps=len(z['trace']))
        assert z['steps']==z['construction']+z['residual'] and sum(z['branch_steps'].values())==z['residual']
        if ref['label'] in items:
            lo,hi=items[ref['label']]['inherited_bounds'];assert all(lo<=a<=b<=hi for a,b in z['branch_bounds'].values())
    for z in data['fair']:
        ref=refs[z['index']];replay(ref,z)
    for z in data['prefix']:
        prior=previous[z['index']];ref=next(r for r in refs if r['label']==z['label'] and r['copies']==1);assert z['trace'][:z['prefix_len']]==prior['trace'];replay(ref,z)
    for c in data['chains']:
        r=c['reference'];z=c['fair'];u=Universe.from_state(r['initial']);orig=Universe.from_state(r['original'])
        for p in r['trace']:u.rewrite(*p);assert not free(u)
        assert u.state()==r['final'];stats.update(chain_replays=1,chain_reference_steps=len(r['trace']))
        for out in r['outputs']:assert verify_mapping(orig,component(u,set(out)),dict(zip(canonical_order(orig),out)))
        q,_=quote(orig);archive=set(r['archive_ids']);assert mapping(q,component(u,archive-{min(set(u.agents)&{a for a,_ in r['initial']['agents']})}));assert not component(u,archive).active_pairs()
        replay(r,z)
    assert norm(commute())==read('g183_commutation.json')
    if full:assert norm(run())==data
    return dict(experiment=data['stats'],replay=dict(stats),commutation=read('g183_commutation.json')['stats'],full_regeneration=full,native_global_completion_signal=False,template_retention=True,controller_renewal=False,exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo('--full' in sys.argv),indent=2))
