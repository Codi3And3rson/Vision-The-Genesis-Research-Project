from g098_barriers import *

def connected_patches(u,maxsize):
    adj={a:set() for a in u.agents}
    for (a,p),(b,q) in u.wires.items():
        if a!=b:adj[a].add(b)
    cur={frozenset(p) for p in u.active_pairs() if kind(u,p)=={'gamma','delta'}}
    for n in range(2,maxsize+1):
        for ids in sorted(cur,key=lambda a:tuple(sorted(a))):yield ids
        if n<maxsize:cur={s|{a} for s in cur for a in set().union(*(adj[x] for x in s))-s}

def search(u,color,maxsize=7,steps=20,budget=250,cache=None):
    if cache is None:cache=set()
    c=Counter()
    for ids in connected_patches(u,maxsize):
        a=induced(u,set(ids));key=(color,canon(a))
        if key in cache:continue
        cache.add(key);c['patches']+=1
        for mode in ('mixed','cleanup'):
            v=Universe.from_state(a.state());pairs=[];c['walks']+=1
            for _ in range(steps):
                ps=[p for p in v.active_pairs() if allowed(v,p,color)]
                if not ps:break
                p=min(ps,key=lambda p:((kind(v,p)=={'gamma','delta'})==(mode=='cleanup'),p));v.rewrite(*p);pairs.append(p);c['rewrites']+=1
                if len(v.agents)>len(a.agents):
                    m=embedding(a,v)
                    if m:return dict(status='pump',patch=a.state(),pairs=pairs,mapping=m,increment=len(v.agents)-len(a.agents),counts=dict(c))
        if c['patches']>=budget:break
    return dict(status='unresolved',counts=dict(c))

def refine():
    sources=[]
    for r in load('g098_inherited.json')['rows']:
        if r['delta']['status']=='overflow':sources.append((f"{r['group']}:{r['index']}",r['initial'],'delta',r['delta']['prefix']))
    for n in (6,8,10):
        for i,r in enumerate(load(f'g098_barrier_{n}.json')['rows']):
            if r['status']=='overflow':
                assert len(r['phases'])==1
                a=r['phases'][0];sources.append((f'barrier:{n}:{i}',r['initial'],a['color'],a['prefix']))
    rows=[];cache=set()
    for name,s,color,prefix in sources:
        u=Universe.from_state(s);u.capacity=512;u.fuel=1000000;path=[];cnt=Counter();w=None
        for i in range(min(len(prefix),24)+1):
            if i:
                p=prefix[i-1];u.rewrite(*p);path.append(p)
            if i not in (0,1,2,3,4,6,8,12,16,24):continue
            w=search(u,color,7,20,200,cache);cnt.update(w['counts'])
            if w['status']=='pump':
                w['context']=u.state();w['replay']=replay(u,w['patch'],w['pairs'],8);break
        row=dict(name=name,color=color,initial=s,prefix=path,counts=dict(cnt),witness=w,status=w['status']);rows.append(row);print(name,row['status'],dict(cnt),flush=True);save('g098_refined.json',dict(rows=rows,counts=dict(Counter(r['status'] for r in rows))))

if __name__=='__main__':refine()

def refine_last():
    r=next(r for r in load('g098_inherited.json')['rows'] if r['group']=='G097' and r['index']==3);u=Universe.from_state(r['initial']);u.capacity=512;u.fuel=1000000;cache=set();cnt=Counter();path=[];w=None
    for i in range(13):
        if i:
            p=r['delta']['prefix'][i-1];u.rewrite(*p);path.append(p)
        if i not in (0,1,2,3,4,6,8,12):continue
        w=search(u,'delta',9,28,550,cache);cnt.update(w['counts'])
        if w['status']=='pump':
            w['context']=u.state();w['replay']=replay(u,w['patch'],w['pairs'],8);break
    d=dict(name='G097:3',color='delta',initial=r['initial'],prefix=path,counts=dict(cnt),witness=w,status=w['status']);save('g098_last.json',d);return d
