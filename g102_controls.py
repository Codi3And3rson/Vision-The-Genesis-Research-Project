from g102_transport import *

def controls():
    rows=[]
    chosen=set([0,2,4,6,8,10,12,14,16,18,20,22,24,28,32]+list(range(72,84)))
    for i,(g,s) in enumerate(targets()):
        if i not in chosen or 'epsilon' in fresh(s).agents.values():continue
        a=audit(s,depth=15,bound=24,limit=60,reverse_depth=1);b=closure(s,bound=32,limit=350)
        rows.append(dict(index=i,group=g,search=a,closure=b));write('g102_controls.json',rows)
        print(i,g,b['status'],a['inverse'].get('pump_cycle',0)+a['inverse'].get('pump_catalogue',0),flush=True)
    return rows

def hidden():
    rows=[];seen=set();stats=Counter()
    for r in read('g095_cycle_growth.json'):
        u=fresh(r['initial']);k=canon(u)
        if k in seen:continue
        seen.add(k);w=screen(u)
        if not w:continue
        for p in u.active_pairs():
            v=fork(u);v.rewrite(*p);stats['edges']+=1
            if screen(v):continue
            # Exact native inverse link, source is certified, descendant loses all immediate screens.
            seq=concrete_growth(u,w,8);a=transport(u.state(),p,seq);stats['hidden']+=1
            assert len(a['alternative_end']['agents'])>=len(a['original_end']['agents'])-2
            rows.append(dict(initial=u.state(),target=v.state(),pair=p,witness=w,sequence=seq,transport=a))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='controls':controls()
    else:
        z=hidden();write('g102_hidden.json',z);print(z['stats'])
