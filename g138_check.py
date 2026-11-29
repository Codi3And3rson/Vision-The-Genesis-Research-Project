"""Independent native construction-prefix ideal closure and local module truth table."""
import json,itertools
from collections import defaultdict
from g138_signals import reference
from g135_identity import State,clone
from g137_inverse import components,cut,wirelist
from genesis_kernel import Universe

def ideals(r):
    ref,events=reference(r);T=len(events);states={0:State(r['initial'])};counts={0:1};edges=0;checks=0
    for mask in range(1<<T):
        if mask not in states:continue
        s=states[mask];active=s.active()
        for j,t in enumerate(events):
            if mask>>j&1 or t not in active:continue
            m=mask|(1<<j);v=State(s.u);v.token=s.token.copy();v.done=s.done.copy();v.step(active[t],('construction',j));edges+=1
            if m in states:assert v.graph()==states[m].graph();checks+=1
            else:states[m]=v
            counts[m]=counts.get(m,0)+counts[mask]
    goal=(1<<T)-1;assert goal in states and states[goal].graph()==ref.graph();assert all(mask==goal or any(not mask>>j&1 and t in s.active() for j,t in enumerate(events)) for mask,s in states.items())
    return dict(events=T,ideals=len(states),transitions=edges,commuting_comparisons=checks,linear_extensions=counts[goal],constructor_only_peak=max(len(s.u.agents) for s in states.values()))

def local():
    # Independent local module check with named terminals; no daughter templates or inherited selector used.
    out=[]
    for symbols in itertools.product(('gamma','delta'),repeat=4):
        u=Universe(capacity=100,fuel=100);A,B,X,Y=[u.new_agent(s) for s in symbols];ends=[(u.new_agent('epsilon'),0) for _ in range(4)]
        u.connect((A,0),(B,0));u.connect((A,1),(A,2));u.connect((B,1),(X,0));u.connect((B,2),(Y,0))
        for p,q in zip(((X,1),(X,2),(Y,1),(Y,2)),ends):u.connect(p,q)
        n=u.next_id;rule=u.rewrite(A,B);born=list(range(n,u.next_id));signals=[]
        if rule=='gamma-delta':
            sig=tuple(born[:2] if symbols[0]=='gamma' else born[2:]);signals=[u.agents[i] for i in sig];assert sig in u.active_pairs()
            h=born[2:] if symbols[0]=='gamma' else born[:2];good=all(u.agents[j]==u.agents[i] for i,j in zip((X,Y),h))
            if good:
                for p in [sig,tuple(sorted((X,h[0]))),tuple(sorted((Y,h[1])))]:u.rewrite(*p)
                assert set(u.agents)=={a for a,b in ends};join=sorted((ends.index(a),ends.index(b)) for a,b in wirelist(u));expected=[(0,1),(2,3)] if signals[0]=='delta' else [(0,3),(1,2)];assert join==expected
            else:join=None
        else:good=False;join=None
        out.append(dict(symbols=symbols,first_rule=rule,signal_species=signals,valid_selector=good,terminal_matching=join))
    assert sum(x['valid_selector'] for x in out)==2
    return out

def run():
    rows=[]
    for choice in json.load(open('g138_signals.json'))['rows']:
        for r in choice['branches']:rows.append(dict(type='selector',variant=choice['variant'],symbol=r['symbol'],**ideals(r)))
    for fn in ('g138_stages.json','g138_extend.json'):
        for r in json.load(open(fn))['rows']:rows.append(dict(type='assembly',births=r['surviving_count'],**ideals(r)))
    return dict(rows=rows,local=local())
if __name__=='__main__':json.dump(run(),open('g138_check.json','w'),indent=2)
