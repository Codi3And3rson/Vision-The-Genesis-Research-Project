import sys
from g196_audit import *
if __name__=='__main__':
    p=read('g196_profiles.json');s=read('g196_search.json');a=read('g196_audit.json');r=p['rows'];z=s['rows']
    if '--full' in sys.argv:
        assert json.loads(json.dumps(run_profiles()))==p
        assert json.loads(json.dumps(run_search(p)))==s
        b=audit_profiles(p);b['balance']=audit_balance();b['shared']=shared_continuation(p,b);assert json.loads(json.dumps(b))==a
    print(json.dumps(dict(profiles=len(r),outcomes=Counter(x['status'] for x in r),signatures=p['signatures'],endpoints=p['endpoints'],rules=sum((Counter(x['totals']) for x in r),Counter()),annihilation_events=sum((Counter(q['ann']) for x in r for q in x['rounds']),Counter()),observed_parent_returns=sum(len(x['returns']) for x in r),audit=a['stats'],balance=a['balance'],shared=len(a['shared']),shared_persistent_steps=sum(x['persistent_steps'] for x in a['shared']),shared_other_steps=sum(x['other_steps'] for x in a['shared']),search_outcomes=Counter(x['status'] for x in z),search_states=sum(x['states'] for x in z),search=sum((Counter(x['stats']) for x in z),Counter()),suffix_audit=sum((Counter(x['audit']) for x in z),Counter()),autonomous_reproduction=False),indent=2))
