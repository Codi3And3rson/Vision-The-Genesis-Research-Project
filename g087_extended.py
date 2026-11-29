"""Second-pass cooperative audit, targeted gate contraction and bound refinement."""
import json
from collections import Counter
from g087_sharing import *
from g086_experiment import preparation_literal
from g064_recurrence import native_step

def gate_contractions():
    # Remove k and j, and use both clean-born gamma children as the carrier and successor.
    dead={S['k'],S['j']};k={a:t for a,t in BASE.agents.items() if a not in dead}
    kept=[e for e in EDGES if all(a[0] not in dead for a in e)]
    results=[]
    for output,collector in (((S['f'],1),(S['v'],1)),((S['v'],1),(S['f'],1))):
        es=norm(kept+[(output,(X,0)),(collector,(DOCKS[0],1))])
        u=build(k,es);a=audit(u,limit=5000);results.append(a)
    return results

def replay_example(a,label):
    v=Universe.from_state(a['initial']);trace=[]
    for p in a['examples'][label]['pairs']:
        trace.append(native_step(v,tuple(p)))
    assert v.state()==a['examples'][label]['state']
    return trace

def run():
    r=json.loads((ROOT/'g087_results.json').read_text());results=[];tot=Counter();success=[];progress=Counter()
    for k,e,d,f in candidates():
        a=audit(build(k,e),limit=400,stop=True,cooperative=True);c=a['counts'];status='rejected' if c.get('unsafe') or c.get('terminal_reject') else 'inconclusive' if any('bound' in x for x in c) else 'strict'
        row=dict(deleted=d,flip=f,kinds=k,edges=e,status=status,counts=c,states=a['states'],best=a['best'],reasons=a['reasons']);results.append(row);tot[status]+=1;tot['states']+=a['states'];progress[a['best']]+=1
        if status=='strict':success.append(dict(row=row,audit=a));print('SUCCESS',row,flush=True)
    print('cooperative',len(results),tot,progress,flush=True)
    retry=[]
    for name,rows,coop in [('strict',r['rows'],False),('cooperative',results,True)]:
        for i,row in enumerate(rows):
            if row['status']!='inconclusive':continue
            k={int(a):t for a,t in row['kinds'].items()};e=norm(row['edges']);a=audit(build(k,e),limit=4000,stop=True,cooperative=coop);c=a['counts'];status='rejected' if c.get('unsafe') or c.get('terminal_reject') else 'inconclusive' if any('bound' in x for x in c) else 'strict';retry.append(dict(family=name,index=i,status=status,counts=c,states=a['states'],examples=a['examples']));print('retry',name,i,status,c,flush=True)
    gates=gate_contractions();print('gates',[(a['counts'],a['states'],a['reasons']) for a in gates],flush=True)
    baseline=[old_audit(n) for n in (1,2,4,8,16)];assert all(a['counts']=={'strict':33440**a['n']} for a in baseline)
    for a in gates:
        for label in a['examples']:replay_example(a,label)
    out=dict(cooperative=dict(summary=dict(tot),rows=results,progress=dict(progress),success=success),retry=retry,gates=gates,baseline=baseline,calibration_cooperative=audit(BASE,cooperative=True),literal_preparation=preparation_literal())
    (ROOT/'g087_extended.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    return out
if __name__=='__main__':run()
