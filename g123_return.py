"""Weaker necessary return-obligation queries on remaining templates."""
from g123_experiment import *
def check_return(row):
    return dict(group=row['group'],spec=row['spec'],result=query(row['spec'],'any_return',timeout=2200))
def experiment():
    todo=[r for r in read('g123_search.json')['rows'] if 'any_return' not in r];rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as p:
        for r in p.map(check_return,todo,chunksize=1):
            rows.append(r);stats[r['result']['status']]+=1
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g123_return.json',r);print(r['stats'])
