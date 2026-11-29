"""Complete the remaining handshake-selected queries."""
from g126_handshake import *
def run():
    first=read('g126_target.json');done={json.dumps(r['spec'],sort_keys=True) for r in first['rows']};s=targeted_specs();rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(target_query,(r for r in s['rows'] if json.dumps(r['spec'],sort_keys=True) not in done),chunksize=2):
            rows.append(r);stats['budget_'+r['budget']]+=1;stats['compensated_'+r['compensated']]+=1
            if len(rows)%100==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=run();write('g126_full.json',r);print(r['stats'],flush=True)
