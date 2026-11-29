"""Regenerate all G-169 causal closure and dependency evidence."""
from g169_ideal import *
from g169_audit import short_audit
from g169_positive import run as positive

def norm(x):return json.loads(json.dumps(x))
def verify_case(r,z):
    R=clone(r['remainder']);P=clone(r['root']);q=quota(R,P,z['K']);assert list(q)==z['quota'];h,b=quota_wave(R,q)
    assert norm(h.events)==z['events'] and h.ends==z['round_ends'] and b==z['blocked']
    s,stats,complete=covers(h,q,len(blocks(P)));assert len(s)==z['covers'] and stats==z['cover_stats'] and complete==z['cover_complete']
    f=finish(h,R,P,q,z['K'],s) if complete else dict(complete=False,stats={},witness=None)
    assert norm(f)==z['finish'];return complete and f['complete'] and not f['witness']

def demo():
    r=load('g168_repair.json')['rows'];z=load('g169_ideals.json')['rows'];a=load('g169_audit.json')['rows'];p=load('g169_positive.json');assert len(r)==6 and len(z)==12 and len(a)==31
    for x in a:
        t=short_audit(clone(x['root']),tuple(x['q']));assert norm(t)=={k:v for k,v in x.items() if k not in ('label','root')}
    assert norm(positive())==p
    for x in r:
        R=clone(x['remainder']);P=clone(x['root']);q=quota(R,P,0);assert len(blocks(R))+q[0]-2*sum(q)>len(blocks(P))
    closed=0
    for x,t in zip([x for x in r for _ in range(2)],z):
        assert x['label']==t['label'];closed+=verify_case(x,t)
    assert closed==12
    c=sum((collections.Counter(x['cover_stats']) for x in z),collections.Counter());f=sum((collections.Counter(x['finish']['stats']) for x in z),collections.Counter())
    return dict(cases=12,closed_negative=closed,inherited_zero_defect_exclusions=6,causal_events=sum(len(x['events']) for x in z),rounds=sum(len(x['round_ends']) for x in z),blocked_pair_incidences=sum(x['blocked'] for x in z),covers=sum(x['covers'] for x in z),cover_stats=dict(c),extension_stats=dict(f),dependency_audit=dict(roots=len(a),native_trials=sum(x['native_trials'] for x in a),ideals=sum(x['ideals'] for x in a),cover_audits=sum(x['cover_audits'] for x in a)),positive_witnesses=len(p['rows']),exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
