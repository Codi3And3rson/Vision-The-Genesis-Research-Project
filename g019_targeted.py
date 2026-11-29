"""Reproducible exploratory mutations around the first ID-invariant four-response witness."""
from __future__ import annotations
import argparse,json,random
from pathlib import Path
from collections import Counter
from g018_search import initial
from g019_lab import mutate,run_unique, relabel_checks
from genesis_kernel import Universe

def search(iterations=10000,seed=197019):
    rng=random.Random(seed)
    base,anchor=initial(37726,size=13)
    pool=[(base,4)]; best=4;best_world=base.state();counts=Counter();mutations=0
    for i in range(iterations):
        # Biased toward promising parents, with diversity among three- and four-response branches.
        parent=pool[rng.randrange(len(pool))][0]
        candidate=mutate(parent,anchor,rng.getrandbits(60))
        if candidate is None:continue
        mutations+=1
        response=run_unique(candidate,anchor,'d'*7)
        score=response['streak'];counts[str(score)]+=1
        if score>best:best=score;best_world=candidate.state()
        if score>=3:
            pool.append((candidate,score))
            if len(pool)>40:
                good=[x for x in pool if x[1]>=best]
                others=[x for x in pool if x[1]<best]
                pool=good[:25]+rng.sample(others,min(len(others),max(0,40-min(25,len(good)))))
        if best>=7:break
    winner=Universe.from_state(best_world)
    return {'parameters':{'base':37726,'size':13,'mutation_attempt_budget':iterations,'seed':seed,'receiver':list(anchor)},
        'actual_iterations':i+1,'valid_mutations':mutations,'score_counts':dict(counts),'best_streak':best,
        'best_world':best_world,'best_run':run_unique(winner,anchor,'d'*9),
        'node_id_checks':relabel_checks(winner,anchor,'d'*9,32)}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--iterations',type=int,default=10000);parser.add_argument('--output',default='g019_targeted.json');args=parser.parse_args()
    res=search(iterations=args.iterations)
    Path(args.output).write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
    print({'valid_mutations':res['valid_mutations'],'best':res['best_streak'],'scores':res['score_counts'],'relabel':res['node_id_checks']['passed']})
