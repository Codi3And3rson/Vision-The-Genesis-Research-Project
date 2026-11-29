from g132_expand import *
from g131_realize import select

def experiment():
    r=[x for z in read('g132_refine.json')['rows'] for x in z['rows'] if x['spec']['order'].count('M')==8];r.sort(key=lambda x:(x['result']['gain'],-x['result']['covered_ann'],-x['result']['covered_creation']));gs=select(r)[:2];jobs=[(f'adaptive_{i}',x['spec'],None,x['result']) for i,x in enumerate(gs)];rows=[]
    with ProcessPoolExecutor(max_workers=2) as p:
        for x in p.map(search,jobs):rows.append(x);print(x['name'],x['stats'],x['hist'][:8],flush=True)
    out=dict(rows=rows);write('g132_adaptive.json',out)
    rs=[x for z in rows for x in z['rows'] if x['result']['gain']<6 or (x['result']['gain']==6 and x['result']['covered_ann']>5)];rs.sort(key=lambda x:(x['result']['gain'],-x['result']['covered_ann']));groups=select(rs)[:3];tasks=[];rng=random.Random(132004)
    for x in groups:
        o=x['spec']['order'];v=o.copy();rng.shuffle(v);tasks.extend((x,p,not x['result']['cycles']) for p in (o,v))
    results=[]
    with ProcessPoolExecutor(max_workers=2) as p:
        for x in p.map(realize,tasks):results.append(x);print(x['source'],x['phase_result']['gain'],x['phase_result']['covered_ann'],x.get('native_status'),flush=True)
    write('g132_adaptive_native.json',dict(groups=groups,rows=results))
if __name__=='__main__':experiment()
