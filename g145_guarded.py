"""Composition of G143 native-born guard with G145 delayed rendezvous."""
from g145_rendezvous import *
from g143_guard import insert,discharge
from g143_multi import module,boundary_projection

def guarded(r,seed):
    u=clone(r['root']);pending={tuple(q) for q in r['gate_pairs']+r['tap_pairs']+r['relay_pairs']};p0=set(pending);gp={tuple(q) for q in r['gate_pairs']};pp={tuple(q) for q in r['tap_pairs']};assert not pp&set(u.active_pairs());q=min(gp);assert q in u.active_pairs();gone={a for p in pending for a in p};rng=random.Random(seed);edge=rng.choice([w for w in wires(u) if not {w[0][0],w[1][0]}&gone and max(w[0][0],w[1][0])<min(gone)]);g=insert(u,tuple((a,0) for a in q),edge,'latent_gamma');gm=module(g);root=u.state();ref=clone(r['initial_projection']);assert same(certificate(boundary_projection(u,[gm]),pending)[0],ref);assert q not in u.active_pairs();bound=r['bound']+6;stats=Counter();trace=[];peak=len(u.agents);completed=None
    for j in range(160):
        live=gm['live'];gone={a for p in pending for a in p};opts=u.active_pairs();special=[p for p in opts if p in pending or set(p)<=live];regular=[p for p in opts if p not in special];assert all(not set(p)&(live|gone) for p in regular) and set(regular)<=set(ref.active_pairs());pool=regular if j<48 and regular else special if j>=96 and (pending or live) else opts;p=rng.choice(pool);n=u.next_id;rule=u.rewrite(*p);trace.append(p)
        if set(p)<=live:live.difference_update(p);live.update(range(n,u.next_id));stats['guard_steps']+=1
        elif p in pending:pending.remove(p);stats['rendezvous_steps']+=1
        else:ref.next_id=n;assert ref.rewrite(*p)==rule;stats['ordinary_steps']+=1
        assert same(certificate(boundary_projection(u,[gm]),pending)[0],ref);stats['strand_checks']+=1
        v,_,_=discharge(u,live);assert same(native(v,pending)[0],ref);stats['independent_checks']+=1
        assert len(u.agents)==len(ref.agents)+2*len(pending)+len(live) and len(u.agents)<=bound;peak=max(peak,len(u.agents))
        if not pending and not live and completed is None:completed=j+1
    assert completed and not pending and not gm['live'] and same(u,ref);return dict(parent=r['parent'],branch=r['branch'],root=root,guard=g,masked_gate=q,trace=trace,initial_projection=r['initial_projection'],pending=sorted(p0),bound=bound,peak=peak,completed=completed,output=u.state(),stats=dict(stats))

def main():
    z=json.load(open('g145_rendezvous.json'));rows=[];s=Counter()
    for p in ('parent','72','264','278','371'):
        for i in range(3):
            r=next(r for r in z['rows'] if r['parent']==p and r['branch']==i and not r['initial_taps']);x=guarded(r,145900+len(rows));rows.append(x);s.update(x['stats'])
    json.dump(dict(rows=rows,stats=dict(s)),open('g145_guarded.json','w'),indent=2);print(len(rows),dict(s),flush=True)
if __name__=='__main__':main()
