from g132_expand import *
from g132_strands import classes,query
from g131_shapes import shape

def run():
    prior=read('g132_expand.json')['rows'];rs=[r for z in prior for r in z['rows']];rs.sort(key=lambda r:(r['result']['gain'],-r['result']['covered_ann'],-r['result']['covered_creation']));groups=[]
    for M in (6,8):
        r=[r for r in rs if r['spec']['order'].count('M')==M];groups+=select(r)[:(2 if M==6 else 4)]
    jobs=[(f'refine_{i}',r['spec'],None,r['result']) for i,r in enumerate(groups)];rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(search,jobs,chunksize=1):
            rows.append(r);print(r['name'],r['stats'],r['hist'][:8],flush=True);write('g132_refine.json',dict(rows=rows))
    basekeys={tuple(r['spec']['g']+r['spec']['d']) for r in rs};new=[r for z in rows for r in z['rows'] if tuple(r['spec']['g']+r['spec']['d']) not in basekeys];new.sort(key=lambda r:(r['result']['gain'],-r['result']['covered_ann'],-r['result']['covered_creation']));gs=[]
    for M in (6,8):
        r=[r for r in new if r['spec']['order'].count('M')==M];gs+=select(r)[:3]
    # Only attempt new phase shapes not isomorphic to already realized groups.
    old=read('g132_realize.json')['groups'];allgs=select(old+gs);gs=allgs[len(select(old)):];rng=random.Random(132003);tasks=[]
    for r in gs:
        o=r['spec']['order'];v=o.copy();rng.shuffle(v);tasks.extend((r,p,not r['result']['cycles']) for p in (o,v))
    print('refined native tasks',len(tasks),[(r['result']['gain'],r['result']['covered_ann'],r['result']['covered_creation']) for r in gs],flush=True)
    results=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(realize,tasks,chunksize=1):
            results.append(r);print(r['source'],r['timing_status'],r.get('native_status'),r.get('connected'),flush=True);write('g132_refined_native.json',dict(groups=gs,rows=results))
    write('g132_refined_native.json',dict(groups=gs,rows=results))
if __name__=='__main__':run()
