"""Standalone standard-library demonstration of safe guard transport."""
from g143_guard import *
from g143_multi import check_trace

def main():
    z=json.load(open(ROOT/'g143_guard.json'));r=next(r for r in z['rows'] if r['pair']==['264','264'] and r['kind']=='latent_gamma' and r['stats'].get('interface_touch_gamma-delta'))
    stats=check_trace(r);u=clone(r['output']);rng=random.Random(143);peak=len(u.agents)
    for _ in range(4096):
        ps=u.active_pairs();assert ps;u.rewrite(*rng.choice(ps));peak=max(peak,len(u.agents));assert peak<=104
    print(json.dumps(dict(pair=r['pair'],kind=r['kind'],native_guard_steps=r['stats']['guard_steps'],projected_steps=r['stats']['projected_steps'],independent_checks=stats['strand_checks'],boundary_changes=r['stats']['boundary_changes'],root_upper_bound=r['bound'],post_release_maximum=104,random_continuation_steps=4096,random_peak=peak),indent=2))
if __name__=='__main__':main()
