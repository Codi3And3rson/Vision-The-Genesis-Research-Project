"""Reproducibility entry point for G088 (full inverse run optional)."""
from collections import Counter
from itertools import combinations
import json,sys
from g088_collector import *
from g086_cleanup import audit as integrated

def reverse_calibration():
    u=local_baseline();a=audit(u);rows=[]
    for pair in a['examples']['strict']['pairs']:
        before=Universe.from_state(u.state());rule=u.rewrite(*pair);matches=[]
        candidates=inverse_comm(u,FIX) if rule=='gamma-delta' else (item for x,y in combinations(edges(u),2) for item in inverse_ann(u,x,y))
        for v,p in candidates:
            if key(v,FIX)!=key(before,FIX):continue
            w=Universe.from_state(v.state());w.rewrite(*p);assert key(w,FIX)==key(u,FIX)
            matches.append(dict(predecessor=v.state(),pair=p))
        assert matches
        rows.append(dict(rule=rule,pair=pair,before=before.state(),after=u.state(),inverse_matches=matches))
    # Actually receive the native carrier, not just observe readiness.
    p=u.active_pairs();assert len(p)==1 and 3 in p[0];u.rewrite(*p[0]);assert not u.active_pairs() and len(u.agents)==4
    return dict(steps=rows,reception=p[0],received_state=u.state())

def last_inverse():
    t=target();seen={};exposure=((3,0),(6,0))
    for other in edges(t):
        if other==exposure:continue
        for v,p in inverse_ann(t,exposure,other):
            k=key(v,FIX)
            if k in seen:continue
            assert not any(3 in q for q in v.active_pairs());w=Universe.from_state(v.state());w.rewrite(*p);assert key(w,FIX)==key(t,FIX)
            seen[k]=dict(other=other,kind=v.agents[p[0]],state=v.state(),pair=p)
    return dict(count=len(seen),by_second_wire=dict(Counter('loop' if v['other'][0][0]==v['other'][1][0] else 'dock' for v in seen.values())),rows=list(seen.values()))

def collect():
    results={};keys={}
    for name in ('local','sample'):
        r=json.loads((ROOT/f'g088_{name}.json').read_text());keys[name]={key(Universe.from_state(x['initial']),FIX) for x in r['rows']};rr=[]
        for row in r['rows']:
            if row['status']!='inconclusive':continue
            a=audit(Universe.from_state(row['initial']),limit=2000,stop=True);c=a['counts'];status='rejected' if c.get('unsafe') or c.get('terminal_reject') else 'inconclusive' if any('bound' in x for x in c) else 'strict';rr.append(dict(audit=a,status=status))
        results[name]=rr
    results['overlap']=len(keys['local']&keys['sample']);results['calibration']=audit(local_baseline());results['literal']=audit(local_baseline(),limit=50000,literal=True);results['reverse_calibration']=reverse_calibration();results['last_inverse']=last_inverse()
    results['integrated']={}
    for n in (1,2,4,8,16):
        a=integrated(n,trace=False);results['integrated'][n]={k:a[k] for k in ('counts','states','peak')}
    (ROOT/'g088_results.json').write_text(json.dumps(results,separators=(',',':'))+'\n');return results
if __name__=='__main__':
    if '--full' in sys.argv:
        for name,gen in [('local',local_candidates()),('sample',sample_candidates())]:
            r=forward_run(gen);(ROOT/f'g088_{name}.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
        r=inverse_search(beam=12);(ROOT/'g088_inverse.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
    r=collect();print('reverse',len(r['reverse_calibration']['steps']),'last',r['last_inverse']['count'],r['last_inverse']['by_second_wire'],'overlap',r['overlap'])
