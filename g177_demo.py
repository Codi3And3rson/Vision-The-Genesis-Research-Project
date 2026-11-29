"""Native replay and deterministic search regeneration for G-177."""
from g177_research import *

def norm(x):return json.loads(json.dumps(x))

def audit():
    out=[]
    for j,r in enumerate(load('g176_ledger.json')['audits']):
        R=clone(r['root']);T=clone(r['target']);K=r['K'];C=Constraints(R,T,K);policies={}
        for p in ('proof','witness','hybrid','random'):
            z=search(C,K,p,177+j,4001);assert z['complete'],(j,p,z)
            if r['expected'] is None:assert z['upper'] is None and z['lower'] is None
            else:assert z['lower']==z['upper']==r['expected'];check(C,R,K,z)
            policies[p]=z
        out.append(dict(index=j,expected=r['expected'],policies=policies))
    return out

def demo(full=False):
    rows=load('g177_results.json')['rows'];states,_=phase_states();D=clone(states[31]);H=clone(states[25]);seen=set();stats=collections.Counter();metrics=collections.defaultdict(collections.Counter)
    for j,r in enumerate(rows):
        P=clone(r['root']);assert len(components(P))==1 and canon(P) not in seen;seen.add(canon(P));v,q,k=ledger_trace(P,r['trace']);assert v.state()==r['final'] and list(q)==r['quota'] and k==r['K'];O=set(r['daughter_ids']);assert O in components(v) and len(components(v))==2
        daughter=sub(v,O);rem=sub(v,set(v.agents)-O);assert canon(daughter)==canon(D);assert len(rem.agents)==len(P.agents) and phi(rem)==phi(P);assert collections.Counter(P.agents.values())==collections.Counter(rem.agents.values());assert (canon(rem)==canon(P))==r['returning']
        for p in r['continuation']:daughter.rewrite(*p);assert len(components(daughter))==1 and 12<=len(daughter.agents)<=52
        assert daughter.state()==r['continuation_final'] and not O&set(daughter.agents)
        stats.update(roots=1,construction_steps=len(r['trace']),continuation_steps=len(r['continuation']),exact_returns=int(r['returning']))
        T,_=product(P,D);C=Constraints(P,T,k);U,_=product(P,H);Z=Constraints(P,U,k)
        for key,A,B in [('endpoint',C,T),('heldout',Z,U)]:
            z=A.solve(P,B,k,2000);assert norm(z)==r[key] and z['complete'] and not z['witness'];stats['endpoint_regenerations']+=1
        for p,a in r['policies'].items():
            if full:assert norm(search(C,k,p,17700+j%6+100*k,81))==a
            if a['mask'] is not None:check(C,P,k,a)
            metrics[p].update(attempts=a['stats']['attempts'],defect_evaluations=a['stats']['defect_evaluations'],lower_sum=a['lower'],ledger_witnesses=int(a['mask'] is not None),completed=int(a['complete']))
    a=audit();assert norm(a)==load('g177_audit.json')['rows'];stats['audit_cases']=len(a);stats['audit_policies']=4*len(a)
    return dict(stats=dict(stats),policies={k:dict(v) for k,v in metrics.items()},full_policy_regeneration=full,returning_constructor=False)
if __name__=='__main__':
    import sys
    if '--audit' in sys.argv:save('g177_audit.json',dict(rows=audit()))
    else:print(json.dumps(demo('--full' in sys.argv),indent=2))
