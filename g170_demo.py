"""Replay the G-170 audit and selected separation certificates. --full also regenerates searches."""
from g169_ideal import *
from g170_retained import retained
from g170_frontier import search, Paths
from g170_dynamic import dynamic
from g170_audit import audit, check
from g170_pruning import run as pruning
from g170_alternative import run as alternative, original_mask


def norm(x):return json.loads(json.dumps(x))

def replay_alternatives():
    roots={r['label']:r for r in load('g168_repair.json')['rows']};z=load('g170_alternatives.json');known=certified();counts=collections.Counter();steps=0;dt=0;stats=collections.Counter()
    for r in z['rows']:
        p=roots[r['label']];P=clone(p['root']);_,q,_=ledger_trace(P,p['split_trace']);h,_=quota_wave(P,q);o=Paths(P,h);old=canon(clone(p['remainder']));keys=set();stats.update(r['stats'])
        for a in r['alternatives']:
            u=clone(P)
            for i,pair in enumerate(a['trace']):
                assert len(components(u))==1;u.rewrite(*pair);steps+=1
            assert u.state()==a['split'] and len(components(u))==2
            D,R=[local(u,x) for x in sorted(components(u),key=len)]
            assert D.state()==a['daughter'] and R.state()==a['remainder'];key=(canon(D),canon(R));assert key[1]!=old and key not in keys;keys.add(key)
            m=original_mask(P,a['trace'],h);assert m==a['mask'];assert o.potential(m)==phi(u);check(P,h,o,m)
            for pair in a['daughter_trace']:D.rewrite(*pair);dt+=1
            assert D.state()==a['daughter_final'] and canon(D) in known
            for t in a['repairs']:
                k=t['K'];qq=quota(R,P,k);assert list(qq)==t['q'];s=t['status'];counts[s]+=1
                if s=='motif_excluded':assert len(blocks(R))+qq[0]-2*sum(qq)+(k+1)//2>len(blocks(P))
                elif s=='invalid_quota':assert min(qq)<0
                else:
                    x=t['result'];assert x['witness'] is None and x['complete']==(s=='closed_negative') and x['K']==k
                    if s=='capped':assert x['stats']['nodes']==x['cap']
    assert sum(counts.values())==144 and stats['novel_remainders']==324
    return dict(screen_stats=dict(stats),retained_certificates=48,replayed_prefix_steps=steps,replayed_daughter_steps=dt,repair_status=dict(counts))

def selected_results():
    f=load('g170_dynamic.json')['rows'];r=load('g170_retained.json')['rows'];sel=[x for x in f if x['label']!='active:18']+r
    assert len(sel)==24 and all(not x['witness'] for x in sel)
    assert sum(x['complete'] for x in sel)==23
    assert [(x['label'],x['K']) for x in sel if not x['complete']]==[('active:18',4)]
    for x in sel:
        assert x['stats']['nodes']<=x['cap'];assert x['complete'] or x['stats']['nodes']==x['cap']
    high=[x for x in sel if x['K']>=3];stats=sum((collections.Counter(x['stats']) for x in high),collections.Counter())
    return dict(cases=len(high),closed_negative=sum(x['complete'] for x in high),inherited_rechecks=sum(x['complete'] for x in sel if x['K']<3),stats=dict(stats),exact_restorations=0)

def replay_order():
    w=load('g170_pruning.json')['order_witness'];u=clone(w['state']);a,b=w['pairs'];outs=[]
    for seq,expected in (([a,b],w['defect_order_ab']),([b,a],w['defect_order_ba'])):
        v=clone(u);ks=[]
        for p in seq:
            old=clone(v);v.rewrite(*p);ks.append(defect(old,v))
        assert ks==expected and sum(ks)==w['total'];outs.append(v)
    assert outs[0].state()==w['final'] and canon(outs[0])==canon(outs[1]);return dict(ab=w['defect_order_ab'],ba=w['defect_order_ba'],total=w['total'])

def demo(regenerate_audits=True,full=False):
    a=load('g170_audit.json');p=load('g170_pruning.json');assert p['stats']['target_controls']==33
    if regenerate_audits:
        assert norm(audit())==a
        assert norm(pruning())==p
    s=selected_results();alt=replay_alternatives();order=replay_order()
    if full:
        roots={r['label']:r for r in load('g168_repair.json')['rows']}
        for file,fn in [('g170_frontiers.json',search),('g170_dynamic.json',dynamic),('g170_retained.json',retained)]:
            for x in load(file)['rows']:
                r=roots[x['label']];z=fn(clone(r['remainder']),clone(r['root']),x['K'],x['cap']);z['label']=x['label'];assert norm(z)==x
        assert norm(alternative())==load('g170_alternatives.json')
    return dict(original=s,alternatives=alt,audit=dict(short_ideals=sum(r['ideals'] for r in a['short']),high_ideals=sum(r['ideals'] for r in a['high']),positive_windows=len(a['positive']),pruning=p['stats'],order_dependence=order),exact_reproduction=False)

if __name__=='__main__':
    import sys
    print(json.dumps(demo(full='--full' in sys.argv),indent=2))
