"""Reproduce the G-191 experiment and independently replay all controls."""
from g191_research import *
from g191_audit import replay
if __name__=='__main__':
    import sys
    z=read('g191_evidence.json');a=read('g191_audit.json');i=read('g191_inverse_audit.json')
    if '--full' in sys.argv:
        assert run()==z
        assert audit()==i
    assert replay(z)==a
    print(json.dumps(dict(daughter_banks=z['daughter_banks'],parent_cases=len(z['rows']),statuses=dict(collections.Counter(r['status'] for r in z['rows'])),search_stats=dict(sum((collections.Counter(r['stats']) for r in z['rows']),collections.Counter())),parent_inverse_stats=dict(sum((collections.Counter(r['inverse_stats']) for r in z['rows']),collections.Counter())),inverse_audit=i['stats'],control_replay=a['stats'],small_split=a['small_split'],exact_reproductive_returns=sum(len(r['hits']) for r in z['rows'])),indent=2))
