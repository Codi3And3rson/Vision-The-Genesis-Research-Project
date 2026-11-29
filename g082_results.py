"""Select and independently replay coupled completion witnesses and unsafe alternatives."""
import json
from collections import Counter
from genesis_kernel import Universe
from g064_recurrence import native_step,verify_mapping
from g066_exchange import induced
from g076_boundary import audit as baseline_audit
from g082_inverse import ROOT, audit_direct
from g081_handoff import audit as carrier_audit

def select(mode):
    d=json.loads((ROOT/f'g082_ancestry_{mode}.json').read_text());best=None;coupled=0
    for w in d['witnesses']:
        u=Universe.from_state(w['initial']);fix=3 if mode=='direct' else 4;dock=3 if mode=='carrier' else None
        for pair in w['examples']['strict']['pairs']:
            before=Universe.from_state(u.state());rule=u.rewrite(*pair);hit=next((h for h in u.active_pairs() if fix in h),None)
            if hit:
                a=next(x for x in hit if x!=fix) if dock is None else u.wires[(dock,1)][0]
                if a in before.agents and before.wires.get((a,1))!=(a,2) and u.wires.get((a,1))==(a,2):
                    coupled+=1;rank=(len(w['initial']['agents']),-w['counts']['strict']/sum(w['counts'].values()))
                    if best is None or rank<best[0]:best=(rank,w,a,u.tick,rule,before.state(),u.state())
                break
    _,w,a,tick,rule,pre,post=best
    initial=Universe.from_state(w['initial']);successor=Universe.from_state(post)
    assert a>=initial.next_id and verify_mapping(induced(initial,[1]),induced(successor,[a]),{1:a})
    traces={}
    for label in ('strict','unsafe'):
        u=Universe.from_state(w['initial']);events=[]
        for p in w['examples'][label]['pairs']:events.append(native_step(u,tuple(p)))
        assert u.state()==w['examples'][label]['state']
        traces[label]=dict(events=events,final=u.state(),enabled=u.active_pairs())
    return dict(mode=mode,coupled_representative_traces=coupled,initial=w['initial'],initial_active=initial.active_pairs(),counts=w['counts'],states=w['states'],successor=a,mapping={1:a},coupling_tick=tick,coupling_rule=rule,before_coupling=pre,after_coupling=post,traces=traces)

def main():
    names=['direct','carrier','ancestry_direct','ancestry_carrier'];summary={m:json.loads((ROOT/f'g082_{m}.json').read_text())['summary'] for m in names}
    baseline=[]
    for n in (1,2,4,8,16):
        r=baseline_audit(n);assert r['counts']=={'strict':400**n};baseline.append(dict(n=n,states=r['states'],counts=r['counts']))
    witnesses=[select('direct'),select('carrier')];controls=[]
    for w in witnesses:
        rows=[];initial=w['initial']
        for i in range(len(initial['wires'])):
            state=dict(initial,wires=[e for j,e in enumerate(initial['wires']) if i!=j]);u=Universe.from_state(state)
            a=audit_direct(u,3) if w['mode']=='direct' else carrier_audit(u,(3,4,5,6),limit=1200)
            rows.append(dict(cut=i,wire=initial['wires'][i],counts=a['counts'],states=a['states']))
        controls.append(dict(mode=w['mode'],rows=rows))
    r=dict(summaries=summary,witnesses=witnesses,baseline=baseline,controls=controls)
    (ROOT/'g082_results.json').write_text(json.dumps(r,indent=2)+'\n');print([(w['mode'],w['counts'],w['coupling_tick']) for w in r['witnesses']]);print(baseline)
if __name__=='__main__':main()
