import sys
from collections import Counter
from g098_barriers import *

def summarize(rows):return dict(Counter(r['status'] for r in rows))
def inherited():
    rows=[]
    for group,i,s in initial_records():
        a=saturate(s,'gamma');b=saturate(s,'delta');r=dict(group=group,index=i,initial=s,gamma=a,delta=b)
        if not any(x['status'] in ('directed_growth','one_color_pump') for x in (a,b)):
            r['alternating']=alternate(s)
        rows.append(r)
    out=dict(catalogue=STATS,records=RECORDS,rows=rows,counts={c:summarize([r[c] for r in rows]) for c in ('gamma','delta')},alternating=summarize([r['alternating'] for r in rows if 'alternating'in r]));save('g098_inherited.json',out);print(out['counts'],out['alternating'],flush=True)

def family(n,attempts):
    rows=[]
    for color in ('gamma','delta'):
        for u,meta in barrier_candidates(n,attempts,98000+n*10+(color=='delta'),color):
            # initial is already a color-preserving barrier; begin in other subsystem
            r=alternate(u.state(),cap=48,steps=72,phases=10,color=other(color));rows.append(dict(initial=u.state(),meta=meta,**r))
    out=dict(n=n,attempts=attempts,counts=summarize(rows),rows=rows);save(f'g098_barrier_{n}.json',out);print(n,len(rows),out['counts'],flush=True)

if __name__=='__main__':
    if sys.argv[1]=='inherited':inherited()
    else:family(int(sys.argv[1]),int(sys.argv[2]))
