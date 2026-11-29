"""Summarize the matched-budget experiments and independently verify certificates."""
from g193_audit import *

def summarize(z):
    summary={}
    for i,m in enumerate(('population','ledger','inventory')):
        a=[t[i] for r in z['rows'] for t in r['tiers']];last=[r['tiers'][-1][i] for r in z['rows']]
        summary[m]=dict(tiers=len(a),tier_status=dict(Counter(x['status'] for x in a)),final_status=dict(Counter(x['status'] for x in last)),states=sum(x['states'] for x in a),stats=dict(sum((Counter(x['stats']) for x in a),Counter())))
    return dict(parents=len(z['rows']),bank_sizes=z['bank_sizes'],controls=len(z['controls']),methods=summary,audit=read('g193_audit.json')['stats'])
if __name__=='__main__':
    import sys
    z=read('g193_evidence.json');assert json.loads(json.dumps(audit(z)))==read('g193_audit.json')
    if '--full' in sys.argv:assert run()==z
    print(json.dumps(summarize(z),indent=2))
