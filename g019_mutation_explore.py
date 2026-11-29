"""Targeted exploratory graph-mutation search near G-018 witnesses, original laws untouched."""
import json,random,argparse
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe
from g018_search import initial,run
from g019_lab import mutate, run_unique, relabel_checks


def search(iterations=6000,seed=20261122):
    rng=random.Random(seed);out=[];global_best=[]
    for index,size in [(25985,9),(8764,13),(10097,13)]:
        base,anchor=initial(index,size=size);init=run(base,anchor,'d'*9,readout='dual',source_policy='nearest')
        pool=[(base, sum(r.get('receiver_changed') and r.get('receiver_survives') and not r.get('attachment_changed_output',True) for r in init['rounds']))]
        best=init['changes'];best_state=base.state();hist=Counter();
        for k in range(iterations):
            parent=rng.choice(pool[:min(len(pool),20)])[0]
            candidate=mutate(parent,anchor,rng.getrandbits(60))
            if candidate is None:continue
            r=run(candidate,anchor,'d'*9,readout='dual',source_policy='nearest')
            # Score the contiguous prefix, not non-consecutive changes.
            score=0
            for x in r['rounds']:
                if x.get('receiver_survives') and x.get('receiver_changed') and x.get('native_output_changes',0)>0 and not x.get('attachment_changed_output',True) and x.get('stop')=='quiescent':score+=1
                else:break
            hist[score]+=1
            if score>best:best=score;best_state=candidate.state()
            if score>=max(2,best-1):
                pool.append((candidate,score));pool=sorted(pool,key=lambda x:x[1],reverse=True)[:30]
            if best>=7:break
        final_u=Universe.from_state(best_state)
        label_free=run_unique(final_u,anchor,'d'*9)
        stats={'base':index,'size':size,'attempted':k+1,'best_streak_with_numeric_tiebreak':best,
               'best_streak_label_free':label_free['streak'],'histogram':dict(hist),'best_initial_state':best_state,
               'fixed_receiver':list(anchor),'label_free_relabel':relabel_checks(final_u,anchor,count=32)}
        out.append(stats)
        print('explored',index,'best',best,'label_free',label_free['streak'],'trials',k+1,flush=True)
    return {'protocol':{'iterations':iterations,'seed':seed,'base_indices':[25985,8764,10097],
            'caveat':'exploratory mutation search around prior witnesses; graph mutations select starts but do not alter runtime rules'},'results':out}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--iterations',type=int,default=6000);a.add_argument('--output',default='g019_mutations.json');args=a.parse_args()
    report=search(iterations=args.iterations)
    Path(args.output).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
