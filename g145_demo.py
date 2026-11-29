"""Standard-library reproduction: verify representative rendezvous and guarded trace."""
import json,random
from g145_verify import replay,orders
from g145_rendezvous import clone,same,certificate,native
from g143_guard import discharge
from g143_multi import module,boundary_projection

def replay_guard(r):
    u=clone(r['root']);ref=clone(r['initial_projection']);pending={tuple(q) for q in r['pending']};gm=module(r['guard']);checks=0
    for p in r['trace']:
        q=tuple(p);n=u.next_id;rule=u.rewrite(*q)
        if set(q)<=gm['live']:gm['live'].difference_update(q);gm['live'].update(range(n,u.next_id))
        elif q in pending:pending.remove(q)
        else:ref.next_id=n;assert ref.rewrite(*q)==rule
        v,_,_=discharge(u,gm['live']);assert same(native(v,pending)[0],ref);assert same(certificate(boundary_projection(u,[gm]),pending)[0],ref)
        assert len(u.agents)==len(ref.agents)+2*len(pending)+len(gm['live']) and len(u.agents)<=r['bound'];checks+=1
    assert not pending and not gm['live'] and same(u,clone(r['output']));return checks

def main():
    z=json.load(open('g145_rendezvous.json'));g=json.load(open('g145_guarded.json'));out=[]
    for i in range(3):
        r=next(r for r in z['rows'] if r['parent']=='264' and r['branch']==i and r['initial_taps']==0);checks=replay(r);o=orders(r);v=clone(r['output']);rng=random.Random(14500+i);peak=len(v.agents)
        for _ in range(1024):v.rewrite(*rng.choice(v.active_pairs()));peak=max(peak,len(v.agents));assert peak<=r['bound']
        gr=next(r for r in g['rows'] if r['parent']=='264' and r['branch']==i);out.append(dict(branch=i,initial_active_taps=r['initial_taps'],prerequisite_gates=len(r['gates']),native_replay_checks=checks,local_orders=o['orders'],guarded_replay_checks=replay_guard(gr),root_bound=r['bound'],guarded_root_bound=gr['bound'],random_steps=1024,random_peak=peak))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
