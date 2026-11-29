"""Follow all-order protected boundary maps, then classify unrestricted dynamics.
Only exact local returns or complete closed reachable-state audits establish bounded recurrence.
"""
from g100_linked import *
from g099_mutual import classify,CAT
from g100_delayed import audit_delayed
from g096_closure import audit as closure
from pathlib import Path

def audit_any(u):
    a=audit(u)
    if a["status"] in ("strict_return","strict_handoff"):return a,"direct"
    b=audit_delayed(u)
    return b,"delayed"

def run():
    rows=[];stats=Counter();depths=Counter();cs=Counter();cache={}
    for f in sorted(Path('.').glob('g100_linked_*.json'))+[Path('g100_delayed.json')]:
        d=json.loads(f.read_text())
        for i,r in enumerate(d['rows']):
            if r['status'] not in ('strict_return','strict_handoff'):continue
            u=Universe.from_state(r['initial']);seen={canon(u):0};trail=[];a=r['audit'];start=u.state();mode='delayed' if f.name=='g100_delayed.json' else 'direct';modes=[]
            for step in range(1,33):
                if a['status'] not in ('strict_return','strict_handoff'):
                    outcome='local_contract_lost';break
                ex=a['examples']['protected'];trail.append(ex['pairs']);modes.append(mode);u=Universe.from_state(ex['terminal']);k=canon(u)
                if k in seen:
                    outcome='closed_burst_cycle';break
                seen[k]=step;a,mode=audit_any(u)
            else:outcome='burst_bound'
            stats[outcome]+=1;depths[len(trail)]+=1
            # Start unrestricted classification at the actual reachable boundary.
            cl=classify(u.state(),cap=64,steps=160,phases=32);cs[cl['status']]+=1
            row=dict(file=f.name,index=i,initial=start,bursts=trail,modes=modes,outcome=outcome,terminal=u.state(),next_local=a['status'],classification=cl)
            if outcome=='closed_burst_cycle':row['closure']=closure(u.state(),bound=64,limit=10000,trace=True)
            rows.append(row)
    out=dict(stats=dict(stats),depths=dict(depths),classifications=dict(cs),rows=rows)
    Path('g100_follow.json').write_text(json.dumps(out,separators=(',',':')));print(stats,depths,cs,flush=True)
if __name__=='__main__':run()
