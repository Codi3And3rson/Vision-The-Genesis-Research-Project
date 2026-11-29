"""Independent exhaustive gate-subset oracle, held-out admission, native replay."""
import json,itertools,random
from collections import Counter
from g145_rendezvous import *

def oracle(u):
    active=[q for q in u.active_pairs() if u.agents[q[0]]==u.agents[q[1]] and u.agents[q[0]] in ('gamma','delta')];initial=set(q for q in active if u.agents[q[0]]=='delta');candidates={};calls=0
    for n in range(1,len(active)+1):
        for gs in itertools.combinations(active,n):
            v=clone(u)
            for q in gs:v.rewrite(*q)
            calls+=1
            pairs=[q for q in v.active_pairs() if v.agents[q[0]]==v.agents[q[1]]=='delta']
            for a,b in itertools.combinations(pairs,2):
                new=int(a not in initial)+int(b not in initial)
                if not new:continue
                taps=tuple(sorted(a+b));s=frozenset(gs);key=(taps,new);old=candidates.setdefault(key,[])
                if not any(x<=s for x in old):old.append(s)
    result={(taps,tuple(sorted(gs)),new) for (taps,new),ss in candidates.items() for gs in ss}
    return result,calls

def replay(r):
    u=clone(r['root']);ref=clone(r['initial_projection']);pending={tuple(q) for q in r['gate_pairs']+r['tap_pairs']+r['relay_pairs']};assert same(native(u,pending)[0],ref);n=0
    for p in r['trace']:
        q=tuple(p);i=u.next_id;rule=u.rewrite(*q)
        if q in pending:pending.remove(q);assert rule in ('gamma-gamma','delta-delta')
        else:ref.next_id=i;assert ref.rewrite(*q)==rule
        assert same(native(u,pending)[0],ref) and len(u.agents)==len(ref.agents)+2*len(pending) and len(u.agents)<=r['bound'];n+=1
    assert not pending and same(u,clone(r['output']));return n

def orders(r):
    u=clone(r['root']);p=tuple(sorted(tuple(q) for q in r['gate_pairs']+r['tap_pairs']+r['relay_pairs']));target=clone(r['initial_projection']);states={0:(u,1)};edges=0;merges=0
    for mask in range(1<<len(p)):
        if mask not in states:continue
        v,count=states[mask];left=[q for i,q in enumerate(p) if not mask>>i&1];ready=set(v.active_pairs())&set(left)
        assert bool(ready)==bool(left)
        for i,q in enumerate(p):
            if q not in ready:continue
            w=clone(v);w.rewrite(*q);m=mask|1<<i;edges+=1
            if m in states:
                old,k=states[m];assert same(w,old);states[m]=(old,k+count);merges+=1
            else:states[m]=(w,count)
    final,num=states[(1<<len(p))-1];assert same(final,target)
    return dict(states=len(states),transitions=edges,commuting_merges=merges,orders=num)

def fixtures():
    # A gate can form two delta pairs through both auxiliary splices.
    u=Universe(capacity=128,fuel=10000);a=[u.new_agent('delta') for _ in range(6)];u.connect((a[0],0),(a[1],0))
    for i in (1,2):u.connect((a[0],i),(a[i+1],0));u.connect((a[1],i),(a[i+3],0))
    assert acquire(u)==[((3,4,5,6),((1,2),),2)]
    good=[(1,2),(3,5),(4,6)];v,d,t=certificate(u,good);assert not v.agents and d[(3,5)]==d[(4,6)]=={(1,2)}
    # Incorrect partner assignment must fail.
    bad=0
    for ps in [[(1,2),(3,4),(5,6)],[(1,2),(3,6),(4,5)]]:
        try:certificate(u,ps)
        except AssertionError:bad+=1
        else:raise AssertionError('bad matching accepted')
    # Removing a required strand must fail.
    w=clone(u);p=(3,0);q=w.wires.pop(p);w.wires.pop(q)
    try:certificate(w,good)
    except AssertionError:bad+=1
    else:raise AssertionError('open principal accepted')
    # Correct final principal match but circular dependency: no initially enabled event.
    w=Universe();a,b,c,d=[w.new_agent('delta') for _ in range(4)]
    for x,y in [((a,0),(c,1)),((b,0),(d,1)),((c,0),(a,1)),((d,0),(b,1))]:w.connect(x,y)
    assert not w.active_pairs()
    try:certificate(w,[(a,b),(c,d)])
    except AssertionError as e:assert 'cyclic rendezvous' in str(e);bad+=1
    else:raise AssertionError('cyclic dependencies accepted')
    return dict(positive=1,negative=bad)

def main():
    z=json.load(open('g145_rendezvous.json'));data=json.load(open('g144_branches.json'));cores=json.load(open('g136_cores.json'))['rows'];rng=random.Random(145887);rows=[];surveys=[];calls=0;comp=0
    for c in cores:
        u=clone(c['min_state']);cnt=Counter()
        for j in range(80):
            for _ in range(rng.randrange(7,31)):u.rewrite(*rng.choice(u.active_pairs()))
            ac=acquire(u);o,n=oracle(u);calls+=n;comp+=1;assert set(ac)==o,(c['id'],j,ac,o);cnt['frontiers']+=1;cnt['candidates']+=len(ac)
            if not ac:cnt['abstained']+=1;continue
            # Fixed ranking: prefer both latent, fewer gates, increasing IDs. No parent identity/target branch/future trace.
            taps,gates,new=ac[0];r=trial(u,taps,gates,c,data,rng.randrange(2**32),steps=96);r['holdout_index']=j;rows.append(r);cnt['accepted']+=1;cnt['both_latent']+=new==2;cnt['branch_'+str(r['branch'])]+=1
        surveys.append(dict(parent=c['id'],counts=dict(cnt)));print(c['id'],dict(cnt),flush=True)
    check=0;os=Counter()
    for r in z['rows']+rows:check+=replay(r);os.update(orders(r))
    stats=Counter()
    for r in rows:stats.update(r['stats'])
    result=dict(survey=surveys,rows=rows,oracle_frontiers=comp,oracle_gate_subsets=calls,replay_checks=check,orders=dict(os),holdout_stats=dict(stats),fixtures=fixtures());json.dump(result,open('g145_verify.json','w'),indent=2);print('TOTAL',len(rows),check,calls,dict(os),result['fixtures'],flush=True)
if __name__=='__main__':main()
