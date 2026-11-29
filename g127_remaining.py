from g127_search import *
def experiment(path):
    rows,_,_=make_specs(path);old=read('g127_search.json')['rows'];done={json.dumps(r['spec'],sort_keys=True) for r in old};rs=[r for r in rows if json.dumps(r['spec'],sort_keys=True) not in done];out=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query,rs,chunksize=2):
            out.append(r);stats[r['status']]+=1;stats['full_'+r['status']]+=not r['cover']['uncovered']
            if len(out)%100==0:print(len(out),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=out)
if __name__=='__main__':
    import sys
    r=experiment(sys.argv[1]);write('g127_remaining.json',r);print(r['stats'],flush=True)
