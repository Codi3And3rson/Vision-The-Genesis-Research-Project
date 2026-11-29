"""First-birth delta obstruction: postpone the initial gamma cleanup.
The proof is in the report; this file replays archived safe witnesses, omitting
only the initial commutation's gamma/gamma cleanup until exposure.
"""
from collections import Counter
import json
from genesis_kernel import Universe
from g082_inverse import ROOT
from g064_recurrence import native_step
from g076_boundary import audit as baseline_audit

def postpone(w,mode,record=False):
    u=Universe.from_state(w['initial']);rec=3 if mode=='direct' else 4
    safe=Universe.from_state(w['initial']);first=None
    pairs=[tuple(p) for p in w['examples']['strict']['pairs']]
    for pair in pairs:
        if set(pair)=={1,2}:first=safe.next_id
        safe.rewrite(*pair)
    assert first is not None
    successor=next(x for x in safe.active_pairs()[0] if x!=rec) if mode=='direct' else safe.wires[(3,1)][0]
    assert successor in (first,first+1)
    cleanup=(first+2,first+3);assert cleanup in pairs
    actual=[];skipped=False;events=[]
    for p in pairs:
        if p==cleanup:skipped=True;continue
        if rec in p:break
        assert p in u.active_pairs(),(p,u.active_pairs())
        if record:events.append(native_step(u,p))
        else:u.rewrite(*p)
        actual.append(p)
        if any(rec in h for h in u.active_pairs()):break
    assert skipped and cleanup in u.active_pairs()
    assert u.agents[successor]=='delta' and u.wires.get((successor,1))!=(successor,2)
    assert any(rec in h for h in u.active_pairs())
    assert {u.wires[(successor,1)][0],u.wires[(successor,2)][0]}==set(cleanup)
    return dict(successor=successor,first_birth=first,omitted_cleanup=cleanup,trace=actual,events=events,final=u.state(),enabled=u.active_pairs())

def main():
    summaries={};examples={}
    for mode in ('direct','carrier'):
        rows=json.loads((ROOT/f'g082_ancestry_{mode}.json').read_text())['witnesses'];counts=Counter();best=None
        for w in rows:
            r=postpone(w,mode);counts['verified_postponements']+=1;counts['first_birth_successors']+=1
            if best is None or len(r['trace'])<best[0]:best=(len(r['trace']),w)
        summaries[mode]=dict(counts);examples[mode]=dict(initial=best[1]['initial'],**postpone(best[1],mode,True))
    baseline=[]
    for n in (1,2,4,8,16):
        r=baseline_audit(n);assert r['counts']=={'strict':400**n};baseline.append(dict(n=n,states=r['states'],counts=r['counts']))
    results=dict(search={m:json.loads((ROOT/f'g083_{m}.json').read_text())['summary'] for m in ('direct','carrier')},obstruction=summaries,examples=examples,baseline=baseline)
    (ROOT/'g083_results.json').write_text(json.dumps(results,indent=2)+'\n');print(summaries,baseline)
if __name__=='__main__':main()
