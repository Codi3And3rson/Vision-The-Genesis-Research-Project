"""Remaining G-121 one-slot templates, and larger saturation controls."""
from g125_shared import *

def remaining():
    for i,r in enumerate(read('g121_slots.json')['rows']):
        if r['unrestricted']=='sat':continue
        for sp,k in product(('g','d'),range(4)):
            yield dict(group='delayed_other_base',index=i,spec={x:r[x] for x in ('order','g','d')}|dict(delays=[[sp,k,1]],scaffold=[]))

def larger(row):
    spec=row['spec'];st,ev,m=build(spec);T=len(ev);s,names=encode(st,ev,m,False);s+='\n'+saturation(st,ev);solver=Solver();status,model=solver.run(s,names,timeout=4000);out={**row,'saturated':status,'population':[len(x) for x in st]}
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);z=analyse(c['initial'],tr,m);assert z['stats']['directed_ann_outputs']==T//4;out['witness']=c;out['routes']=z['stats']
    if status!='unsat':
        q=s+'\n'+compensation(st,ev,m,spec['order'],'balanced');out['balanced'],model=solver.run(q,names,timeout=4000)
        if out['balanced']=='sat':
            u,tr,c=materialize(st,ev,m,model);out['balanced_witness']=c
    return out

def run(todo,fn):
    stats=Counter();rows=[]
    with ProcessPoolExecutor(max_workers=4) as p:
        for r in p.map(fn,todo,chunksize=4):
            rows.append(r);stats[r['group']]+=1;stats['saturated_'+r['saturated']]+=1
            for k in ('shared','balanced'):
                if k in r:stats[k+'_'+r[k]]+=1
            if len(rows)%400==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)

if __name__=='__main__':
    import sys
    job=sys.argv[1]
    r=run(remaining(),query_minimal) if job=='remaining' else run((dict(group='period_'+str(len(r['spec']['order'])),index=i,spec=r['spec']) for i,r in enumerate(read('g123_search.json')['rows']) if r['group']=='known_unrolled'),larger)
    write('g125_'+job+'.json',r);print(r['stats'],flush=True)
