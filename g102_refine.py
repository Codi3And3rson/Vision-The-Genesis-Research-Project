from g102_screen import *
from g097_recurrence import search_patches

def run(color,depth,budget):
    r=next(r for r in read('g102_new_36_48.json') if r['index']==38);u=fresh(r['source']['initial']);prefix=[];cache=set();counts=Counter();seq=[p for a in read(f'g102_refine38_{color}.json')['phases'] for p in a['prefix']]
    for i in range(min(20,len(seq))+1):
        if i:u.rewrite(*seq[i-1]);prefix.append(seq[i-1])
        if i not in (0,3,4,6,8,10,12,16,20):continue
        z=search_patches(u,maximum=depth,steps=24,budget=budget,cache=cache);counts.update(z['counts'])
        if z['status']=='pump':
            m=embedding(fresh(z['patch']),u);assert m
            w=dict(type='patch',patch=z['patch'],pairs=z['pairs'],context_mapping=m,increment=z['increment']);inc=replay_cert(u,w,8)
            d=dict(status='pump',initial=r['source']['initial'],prefix=prefix,terminal=u.state(),witness=w,increment=inc,counts=dict(counts));write('g102_refine38_proof.json',d);print('found',i,inc,dict(counts),flush=True);return d
        print(color,i,dict(counts),flush=True)
        write(f'g102_refine38_patch_{color}.json',dict(status='unresolved',depth=depth,budget=budget,checked_prefix=i,counts=dict(counts)))
    return None
if __name__=='__main__':
    import sys
    run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
