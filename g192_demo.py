from g192_research import *
from g192_audit import audit
if __name__=='__main__':
    import sys
    z=read('g192_evidence.json');a=read('g192_audit.json');assert audit(z)==a
    if '--full' in sys.argv:assert run()==z
    ts=[t for r in z['rows'] for t in r['tiers']];last=[r['tiers'][-1] for r in z['rows']]
    print(json.dumps(dict(daughter_banks=z['daughter_banks'],probes=len(z['probes']),distinct_endpoints=sum(p['eligible'] and p['distinct'] for p in z['probes']),selected=len(last),distinct_signatures=len({tuple(map(tuple,p['signatures'])) for p in z['probes'] if p['label'] in {r['label'] for r in z['rows']}}),search_tiers=len(ts),final_status=dict(Counter(t['status'] for t in last)),tier_status=dict(Counter(t['status'] for t in ts)),parent_expansion=dict(sum((Counter(r['expansion']) for r in z['rows']),Counter())),search_stats=dict(sum((Counter(t['stats']) for t in ts),Counter())),states=sum(t['states'] for t in ts),controls=[dict(daughter=r['daughter'],waste=r['waste'],construction=r['construction'],repair=r['repair']) for r in z['controls']],audit=a['stats'],ledger_vectors=a['ledger_vectors']),indent=2))
