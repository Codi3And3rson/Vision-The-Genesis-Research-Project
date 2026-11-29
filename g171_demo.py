"""Replay every G-171 exclusion and positive/negative audit. --quick skips extended audits."""
from g171_symbolic import *
from g171_experiment import audit
from g171_negative import audit_negative

def norm(x):return json.loads(json.dumps(x))
def replay():
    old=load('g168_repair.json')['rows'];alt=load('g170_alternatives.json')['rows'];roots={r['label']:r for r in old};al={r['label']:r for r in alt};z=load('g171_results.json');counts={}
    for kind,rows in z.items():
        stats=collections.Counter();nroot=0
        for x in rows:
            P=clone(roots[x['label']]['root']);k=x['K']
            if kind=='original':R=clone(roots[x['label']]['remainder']);T=P
            elif kind=='alternatives':
                a=al[x['label']]['alternatives'][x['alternative']];R=clone(a['remainder']);T=P;assert len(a['trace'])==x['split_length'];assert any(t['K']==k and t['status']=='capped' for t in a['repairs'])
            else:
                a=min(al[x['label']]['alternatives'],key=lambda a:len(a['trace']));D=clone(a['daughter' if x['phase']=='early' else 'daughter_final']);assert D.state()==x['daughter'];R=P;T,_=product(P,D)
                if x['phase']=='early':
                    for pair in a['daughter_trace']:D.rewrite(*pair)
                assert canon(D) in certified()
            actual=solve(R,T,k,x['cap']);assert all(norm(actual[key])==x[key] for key in actual), (kind,x['label'],k)
            assert actual['complete'] and actual['witness'] is None;stats.update(actual['stats']);nroot+=actual['root_conflict'] is not None
        counts[kind]=dict(cases=len(rows),closed_negative=len(rows),root_conflicts=nroot,stats=dict(stats))
    assert [len(z[k]) for k in ('original','alternatives','integrated')]==[12,36,60]
    return counts

def demo(quick=False):
    a=load('g171_audit.json');b=load('g171_negative.json')
    if not quick:
        assert norm(audit())==a
        assert norm(audit_negative())==b
    return dict(exclusions=replay(),audit=a['stats'],recurrence_controls=len(a['recurrence']),negative_controls=len(b['rows']),exact_reproduction=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--quick' in sys.argv),indent=2))
