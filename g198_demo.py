from g198_research import *

def main():
    data=[r for n in ('g198_recovery.json','g198_deep.json') for r in read(n)['rows']];union={(r['profile'],tuple(r['quota'])):r['result'] for r in read('g198_union.json')['rows']};st=Counter();cases=set();branches=set()
    for r in data:
        cases.add(r['profile']);branches.add(r['branch'])
        for x in r['rows']:
            f=x['frontier'];assert f['status']=='saturated';st['quota_cases']+=1;st['frontier_interactions']+=len(f['events']);st['frontier_batches']+=len(f['rounds'])
            if x['status']=='bounded_negative':st['propagation_exclusions' if x['cut'] is None else 'native_cut_exclusions']+=1
            else:
                z=union[r['profile'],tuple(f['quota'])];assert z['status']=='quota_impossible';st['union_exclusions']+=1;st['union_nodes']+=z['nodes']
            if x['cut'] is not None:st['cut_states']+=x['cut']['states'];st['cut_trials']+=x['cut']['stats'].get('native_trials',0)
    assert st['quota_cases']==st['propagation_exclusions']+st['native_cut_exclusions']+st['union_exclusions']==209
    print(json.dumps(dict(cases=len(cases),distinct_branches=len(branches),excluded_through=40,conditional=True,**st,independent_frontier_audit=read('g198_audit.json')['stats'],cut_regenerations=len(read('g198_cut_audit.json')['rows']),optional_milp_confirmations=len(read('g198_milp_audit.json')['rows']),autonomous_reproduction=False),indent=2))
if __name__=='__main__':main()
