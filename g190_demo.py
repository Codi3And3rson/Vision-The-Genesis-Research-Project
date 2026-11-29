from g190_audit import *
if __name__=='__main__':
    z=read('g190_evidence.json');a=read('g190_audit.json');r=replay(z);assert r==a['replay'];f=audit_factor();assert f==a['factor']
    print(json.dumps(dict(replay=r,trunk_status=dict(collections.Counter(x['status'] for x in z['trunks'])),search_status=dict(collections.Counter(x['status'] for x in z['searches'])),search_stats=dict(sum((collections.Counter(x['stats']) for x in z['searches']),collections.Counter())),factor_cases=len(f),reachable=sum(x['distance'] is not None for x in f),global_trials=sum(x['global_trials'] for x in f),exact_reproductive_returns=0),indent=2))
