"""Direct global BFS check of independent split restoration and certificate replay."""
from g190_research import *
from g189_synthesis import bridge_targets

def join(A,B):
    u=Universe(capacity=10000,fuel=1000000);attach(u,A);attach(u,B);return u

def audit_factor():
    ws=read('g064_results.json')['witnesses'];roots=[ready(w['initial']) for w in ws];phases=[]
    for w in ws:
        v=ready(w['initial']);ps=[ready(v.state())]
        for p in w['pairs'][:-1]:v.rewrite(*p);ps.append(ready(v.state()))
        phases.append(ps)
    rows=[]
    # Positive and negative cases: all phases, two homologous or cross-family branches,
    # budgets 0..6. Full-graph BFS is independent of factorization.
    for a,b in ((0,0),(0,1),(1,1)):
        for i,j in ((0,0),(0,1),(1,1),(1,2),(2,3),(3,3)):
            U=join(phases[a][i],phases[b][j]);T=join(roots[a],roots[b]);budget=6
            g=exact_branch(U,T,budget,2000);stats=collections.Counter();f=factor(U,roots[a],roots[b],budget,{},stats,512)
            assert g['complete'] and not stats['branch_capped'];assert (g['trace'] is None)==(f is None)
            if f:assert len(g['trace'])==len(f['trace']) and canon(ready(f['final']))==canon(T)
            rows.append(dict(families=[a,b],phases=[i,j],budget=budget,global_states=g['states'],global_trials=g['stats'].get('trials',0),factor_stats=dict(stats),distance=None if f is None else len(f['trace'])))
    # Negative/short budgets on a known repairable split.
    for budget in range(6):
        U=join(phases[0][1],phases[1][1]);T=join(roots[0],roots[1]);g=exact_branch(U,T,budget,2000);stats=collections.Counter();f=factor(U,roots[0],roots[1],budget,{},stats,512)
        assert g['complete'] and not stats['branch_capped'];assert (g['trace'] is None)==(f is None)
        if f:assert len(g['trace'])==len(f['trace'])
        rows.append(dict(families=[0,1],phases=[1,1],budget=budget,global_states=g['states'],global_trials=g['stats'].get('trials',0),factor_stats=dict(stats),distance=None if f is None else len(f['trace'])))
    return rows

def replay(z):
    stats=collections.Counter()
    for ref,t in z['extinction_certificates']:
        u=ready(ref)
        for p in t:u.rewrite(*p);stats['extinction_steps']+=1
        assert not u.agents;stats['extinction_types']+=1
    for r in z['trunks']:
        u=ready(r['initial'])
        for p in r['trace']:u.rewrite(*p);stats['trunk_steps']+=1
        assert u.state()==r['final'];stats['trunks']+=1
    for r in z['controls']:
        u=ready(r['initial']);u.rewrite(*r['trace'][0]);T=ready(r['target']);cs=components(u);assert len(cs)==2 and all(canon(component(u,c))!=canon(T) for c in cs)
        base=u.state();split=len(r['trace'])-1;length=r['branch_lengths'][0];assert split==sum(r['branch_lengths'])
        # Replay both independent branch histories in opposite order using exact mappings.
        t=r['trace'][1:];left=component(u,cs[0]);right=component(u,cs[1]);v=ready(base)
        # Reconstruct local shortest traces from the actual split to target.
        for ids in cs[::-1]:
            ref=component(v,ids);res=exact_branch(ref,T,6,128);assert res['trace'] is not None;_,out=lift(v,ref.state(),ids,res['trace'],[]);assert mapping(T,component(v,out))
        for p in t:u.rewrite(*p)
        assert u.state()==r['final'] and canon(v)==canon(u)==tuple(sorted(canon(T)+canon(T)));stats['control_steps']+=len(r['trace']);stats['controls']+=1
    return dict(stats)
if __name__=='__main__':
    z=read('g190_evidence.json');r=dict(replay=replay(z),factor=audit_factor());open('g190_audit.json','w').write(json.dumps(r,separators=(',',':'))+'\n');print(json.dumps({'replay':r['replay'],'factor_cases':len(r['factor']),'positive':sum(x['distance'] is not None for x in r['factor']),'global_trials':sum(x['global_trials'] for x in r['factor']),'global_states':sum(x['global_states'] for x in r['factor'])},indent=2))
