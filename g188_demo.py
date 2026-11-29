"""Replay selected G-188 certificates, without regenerating the full screen."""
from g188_research import *

def demo():
    r=read('g188_rank.json');s=read('g188_screen.json');b=read('g188_branches.json');coupled=read('g187_coupling.json')['rows'];checks=collections.Counter()
    # Recheck the rotated daughter cycle and all isolated parent periods.
    d4=read('g064_results.json')['witnesses'][0];d14=r['phase14'];ds={'g064':(d4['initial'],d4['pairs']),'g174':(d14['initial'],d14['trace'])}
    for k,(p,t) in ds.items():assert cycle_certificate(p,t,True)==r['daughter_cycles'][k];checks['daughter_cycle_steps']+=len(t)
    for x in r['rows']:
        a=coupled[x['index']];u=Universe.from_state(a['final']);P=Universe.from_state(a['baseline']);D=Universe.from_state(a['target']);assert len(components(u))==x['rank']==x['receivers']+1
        assert mapping(P,component(u,set(a['parent']))) and all(mapping(D,component(u,set(ids))) for ids in a['outputs'])
        p=Universe.from_state(x['initial']);assert mapping(P,p);old=set(p.agents)
        for pair in x['trace']:p.rewrite(*pair);checks['parent_cycle_steps']+=1
        assert p.state()==x['final'] and mapping(P,p) and not old&set(p.agents);checks['rank_certificates']+=1
    # Replay every positive return and all selected short-search root histories.
    indices={i for i,x in enumerate(s['rows']) if x['hits']}|{x['index'] for x in s['selected']}
    for i in sorted(indices):
        x=s['rows'][i];p=Universe.from_state(x['initial']);u=Universe.from_state(x['initial']);hits={h['step']:h for h in x['hits']}
        for j,pair in enumerate(x['trace'],1):
            u.rewrite(*pair);checks['screen_replay_steps']+=1
            if j in hits:
                h=hits[j];assert mapping(p,component(u,set(h['parent'])));assert all(len(o['agents'])==2 and all(t=='epsilon' for _,t in o['agents']) for o in h['others']);checks['return_hits']+=1
        assert u.state()==x['final'];checks['screen_rows']+=1
    for x in s['fragments']:
        u=Universe.from_state(x['initial']);assert len(u.agents)==2
        for pair in x['trace']:u.rewrite(*pair)
        assert not u.agents;checks['extinct_fragment_types']+=1
    assert all(x['result']['status']=='closed' and not x['result']['hits'] for x in s['selected'])
    for x in b['branches']:
        u=Universe.from_state(x['initial'])
        for pair in x['trace']:u.rewrite(*pair);checks['branch_replay_steps']+=1
        assert u.state()==x['final'];checks['branch_rows']+=1
    return dict(checks=dict(checks),screen_candidates=len(s['rows']),screen_status=dict(collections.Counter(x['status'] for x in s['rows'])),selected_searches=len(s['selected']),branch_candidates=len(b['candidates']),exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
