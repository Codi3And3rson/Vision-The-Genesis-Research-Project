"""Complete the generated full-cover sample; not the entire lifetime space."""
from g128_search import *
def experiment():
    c=read('g128_catalogue.json');prev={json.dumps(r['spec'],sort_keys=True) for r in read('g128_search.json')['rows']};selected=[r for r in c['rows'] if not r['cover']['uncovered'] and json.dumps(r['spec'],sort_keys=True) not in prev];stats=Counter();out=[];print('remaining full',len(selected),flush=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query,selected,chunksize=1):
            out.append(r);stats[r['status']]+=1
            if len(out)%20==0:print(len(out),dict(stats),flush=True);write('g128_full.json',dict(stats=dict(stats),rows=out))
    return dict(stats=dict(stats),rows=out)
if __name__=='__main__':
    r=experiment();write('g128_full.json',r);print(r['stats'],flush=True)
