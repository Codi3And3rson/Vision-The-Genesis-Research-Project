from g103_equivalence import *
from g103_recurrence import source_cycles,carry

def read(f):return json.load(open(f))
def chosen():
    rows=read('g103_cores_0_50.json')+read('g103_cores_50_end.json')
    pools={}
    for i,r in enumerate(rows):
        n=len(r['core']['agents'])
        if n>4:pools.setdefault(n,[]).append(i)
    rng=random.Random(103)
    # 10 per core size, all members in smaller strata.
    return rows,sorted(i for n,x in pools.items() for i in rng.sample(x,min(10,len(x))))
def run(lo,hi):
    rows,ids=chosen();cs=source_cycles();out=[]
    for i in ids[lo:hi]:
        r=rows[i];z=minimize(r['core'],extra=2,limit=240,known_floor=4)
        full=dict(r,core=z['core'],path=r['path']+z['path']);verify_path(full)
        q=carry(full,cs[(r['group'],r['index'])]);assert q['repeat'] is not None
        out.append(dict(record=i,search=z,combined=full,carried=q))
    return out
if __name__=='__main__':
    import sys
    lo,hi=map(int,sys.argv[1:]);r=run(lo,hi);json.dump(r,open(f'g103_expanded_{lo}_{hi}.json','w'),separators=(',',':'))
    print(len(r),Counter((len(x['search']['initial']['agents']),len(x['search']['core']['agents'])) for x in r),Counter(x['search']['status'] for x in r),flush=True)
