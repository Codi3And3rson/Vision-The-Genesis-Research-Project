"""Portable G-167 verification and independent replay."""
from g167_research import *

def norm(x):return json.loads(json.dumps(x))
def check(r):
    z=scan(clone(r['root']),*r['settings']);assert norm(z)=={k:r[k] for k in z}
    return z

def independent(r):
    """Recompute component counts after each event with inherited components(), not genealogy tracker."""
    u=clone(r['root']);u.capacity=10000;u.fuel=1000000;S=E=0;last=0;by={h['events']:h for h in r['hist']}
    for i,e in enumerate(r['events'],1):
        p=tuple(e['pair']);assert p in u.active_pairs();c=len(components(u));n=u.next_id;assert u.rewrite(*p)==e['rule'];assert list(range(n,u.next_id))==e['born'];d=len(components(u))-c
        assert d in (-1,0,1) and (d==0 or e['rule']!='gamma-delta');S+=d==1;E+=d==-1
        assert len(components(u))==1+S-E
        if i in by:
            h=by[i];cs=components(u);act={a for p in u.active_pairs() for a in p};assert (len(cs),len(u.agents),sorted(len(s) for s in cs if s&act))==(h['components'],h['population'],h['active_sizes'])
    assert u.state()==r['final'] and S==len(r['splits']) and E==len(r['extinct'])

def bounds(r):
    old=max(h['round']//max(1,min(h['components'],(h['population']-2)//12+1)) for h in r['hist'])
    new=max(h['round']//max(1,min(h['active'],(sum(h['active_sizes'])-2)//12+1)) for h in r['hist'])
    return old,new

def summarize(rs):
    return dict(roots=len(rs),rounds=sum(len(r['hist'])-1 for r in rs),events=sum(len(r['events']) for r in rs),splits=sum(len(r['splits']) for r in rs),extinctions=sum(len(r['extinct']) for r in rs),split_roots=sum(bool(r['splits']) for r in rs),repeated_split_roots=sum(len(r['splits'])>=2 for r in rs),topology_checks=sum(r['topology_checks'] for r in rs),expanding_matches=sum(len(r['matches']) for r in rs),stops=dict(collections.Counter(r['stop'] for r in rs)),improved_bounds=sum(bounds(r)[1]>bounds(r)[0] for r in rs),max_active=dict(collections.Counter(max(h['active'] for h in r['hist']) for r in rs)))

def control_replay(screen,lineages):
    D=clone(phase_states()[0][31]);n=0;steps=0;mn=10000;mx=0
    for r,s in zip(screen,lineages):
        u=clone(r['root']);u.capacity=10000;u.fuel=1000000
        for p in r['control']['trace']:u.rewrite(*p)
        assert u.state()==r['control']['final'];cs=parts(u,u.agents);assert {frozenset(c) for c in cs}=={frozenset(d['ids']) for d in s['daughters']};assert len(cs)==s['n']
        for d in s['daughters']:
            F=set(d['ids']);v=sub(u,F);assert mapping(D,v);lo=hi=len(v.agents)
            for p in d['trace']:
                v.rewrite(*p);lo=min(lo,len(v.agents));hi=max(hi,len(v.agents));assert 12<=len(v.agents)<=52;steps+=1
            assert [lo,hi]==d['range'] and v.state()==d['final'] and not F&set(v.agents);n+=1;mn=min(mn,lo);mx=max(mx,hi)
    return dict(roots=len(screen),daughters=n,steps=steps,range=[mn,mx],turnover=n)

def demo(full=False):
    z=load('g167_screen.json');e=load('g167_extended.json');l=load('g167_lineages.json');rs=z['rows'];ms=e['mutations'];xs=e['rows'];controls=z['controls'];branches=[b for a in l['branches'] for b in a['branches']]
    # Full replay optional; default checks every extended case, calibration and local branch, and a deterministic primary/mutation sample.
    verify=rs+ms+xs+controls+branches if full else rs[::12]+ms[::6]+xs+controls+branches
    for r in verify:check(r)
    for r in xs+controls+branches:independent(r)
    r=next(r for r in xs if r['label']=='prior_split:40');h=r['hist'][119];assert h['components']==1 and r['component_bound'][0]==119
    return dict(primary=summarize(rs),mutations=summarize(ms),extensions=summarize(xs),replayed_scans=len(verify),independent_event_replays=sum(len(r['events']) for r in xs+controls+branches),transient=dict(rounds=len(r['hist'])-1,events=len(r['events']),splits=len(r['splits']),extinctions=len(r['extinct']),single_component_round=h['round'],excluded_lengths_at_most=r['component_bound'][0]),calibration=control_replay(controls,l['controls']),branch_scans=summarize(branches),certified_phase_matches=sum(b['certified_phase_match'] for b in branches),exact_reproductive_constructor=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--full' in sys.argv),indent=2))
