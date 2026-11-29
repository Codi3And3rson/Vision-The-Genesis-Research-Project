"""G-062: strict readiness gate, modified first-token interface; finite succession."""
import json
from pathlib import Path
from genesis_kernel import Universe,digest
from g061_successor import build as parent_build

def build(cut=None, mode='gated'):
    old,edges=parent_build(); u=Universe(capacity=120,fuel=60)
    for k in old.agents.values():u.new_agent(k)
    # C,D gamma cleaners, E delta cleaner, L,R gamma gate, four markers.
    for k in ('gamma','gamma','delta','gamma','gamma','gamma','gamma','gamma','gamma'):u.new_agent(k)
    edges.remove(((5,2),(6,2)));edges.remove(((7,2),(19,1)))
    edges.extend([((5,2),(20,0)),((6,2),(21,0)),((7,2),(22,0)),((22,1),(22,2)),
                  ((20,1),(23,0)),((21,1),(24,0)),((20,2),(25,1)),((21,2),(26,1)),
                  ((23,2),(27,1)),((24,1),(28,1))])
    if mode=='gated':
        edges.remove(((18,2),(7,1)));edges.extend([((18,2),(24,2)),((7,1),(23,1))])
    elif mode=='bypass':pass
    else:raise ValueError(mode)
    if cut is not None:edges.pop(cut)
    for a,b in edges:u.connect(a,b)
    return u,edges

def audit(cut=None,mode='gated'):
    u,edges=build(cut,mode); initial=u.state();seen={};examples={}; nodes=0
    def visit(v,t1=0,t2=0,p=0,q=0,r=0,s=0,received=0,early=False,log=()):
        nonlocal nodes
        key=(digest(v.state()),t1,t2,p,q,r,s,received,early)
        if key in seen:return seen[key]
        nodes+=1; counts=[0,0,0,0]; pairs=v.active_pairs()
        def finish(reason,i):
            counts[i]+=1
            if reason not in examples:examples[reason]={'log':list(log),'state':v.state()}
        if not pairs:
            good=received==2 and all(x not in v.agents for x in (7,t1,t2,p,q,r,s,20,21,22,23,24)) and v.wires.get((25,1))==(26,1) and v.wires.get((27,1))==(28,1)
            finish('early_terminal' if good and early else 'success' if good else 'terminal_rejection', 3 if good and early else 0 if good else 1)
        elif not v.fuel:finish('bounded',2)
        else:
            for pair in pairs:
                a,b,c,d,e,f,n,h=t1,t2,p,q,r,s,received,early
                if pair==(1,2):a=v.next_id
                if pair==(10,11):b=v.next_id
                if 7 in pair:
                    if n!=0 or pair!=tuple(sorted((7,a))) or v.agents.get(a)!='delta' or {v.wires.get((a,1)),v.wires.get((a,2))}!={(20,0),(21,0)}:
                        counts[1]+=1;continue
                    c,d,e,f=range(v.next_id,v.next_id+4);n=1
                if c and c in pair:
                    if n!=1 or pair!=tuple(sorted((c,b))) or v.agents.get(b)!='delta' or v.wires.get((b,1))!=(b,2):counts[1]+=1;continue
                    h=h or not(all(x not in v.agents for x in (d,e,f,20,21,22,23,24)) and {v.wires.get((c,1)),v.wires.get((c,2))}=={(25,1),(26,1)} and v.wires.get((27,1))==(28,1));n=2
                w=Universe.from_state(v.state());start=w.next_id
                try:rule=w.rewrite(*pair)
                except RuntimeError:counts[2]+=1;continue
                sub=visit(w,a,b,c,d,e,f,n,h,log+({'pair':pair,'rule':rule,'born':list(range(start,w.next_id)),'hash':digest(w.state())},))
                for i,x in enumerate(sub):counts[i]+=x
        seen[key]=tuple(counts);return seen[key]
    counts=visit(u)
    return dict(mode=mode,cut=cut,initial=initial,nodes=nodes,success=counts[0],rejected=counts[1],bounded=counts[2],early_terminal=counts[3],examples=examples)

def experiment():return {'objective':'G-062','baseline':audit(),'bypass':audit(mode='bypass'),'cuts':[audit(cut=i) for i in range(len(build()[1]))]}
if __name__=='__main__':
    d=experiment();Path('g062_results.json').write_text(json.dumps(d,indent=2)+'\n')
    for k in ('baseline','bypass','cuts'):
        rows=d[k] if isinstance(d[k],list) else [d[k]]
        print(k,{m:sum(r[m] for r in rows) for m in ('nodes','success','rejected','bounded','early_terminal')})
