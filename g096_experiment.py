"""Reproduce G096 boundedness search; output JSON checkpoints by family."""
import json,sys,random
from collections import Counter
from g096_closure import audit,enumerate_small
from g095_search import generate
from g064_recurrence import canon
from genesis_kernel import Universe

def run(n,attempts=0,bound=24,limit=1500):
    rows=[];cache={};counts=Counter();totals=Counter()
    gen=generate(n,attempts,96000+n) if attempts else enumerate_small(n)
    for u in gen:
        a=audit(u.state(),bound,limit,cache);counts[a['status']]+=1
        totals.update({k:a.get(k,0) for k in ('states','expanded','transitions','cache_hits')})
        rows.append(dict(initial=u.state(),**a))
    return dict(n=n,attempts=attempts,bound=bound,limit=limit,counts=dict(counts),totals=dict(totals),rows=rows)

def retry(rows,bound=48,limit=3000):
    counts=Counter();totals=Counter();out=[];cache={}
    for row in rows:
        if row['status'] not in ('overflow','node_bound'):continue
        a=audit(row['initial'],bound,limit,cache);counts[a['status']]+=1
        totals.update({k:a.get(k,0) for k in ('states','expanded','transitions','cache_hits')})
        out.append(dict(initial=row['initial'],**a))
    return dict(bound=bound,limit=limit,counts=dict(counts),totals=dict(totals),rows=out)

def save(name,d):
    with open(name,'w') as f:json.dump(d,f,separators=(',',':'));f.write('\n')
    print(name,d['counts'],d.get('totals'),flush=True)
if __name__=='__main__':
    n=int(sys.argv[1]);attempts=int(sys.argv[2]) if len(sys.argv)>2 else 0
    save(f'g096_search_{n}.json',run(n,attempts))
