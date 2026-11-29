"""Donor-assisted synthesis with exact final daughter port constraints."""
from g158_inverse import *
from g156_verify import extract

def target():return clone(next(r['min_state'] for r in load('g136_cores.json')['rows'] if r['id']=='264'))

def spec(d,M,k,rng,gs):
    pop=collections.Counter(d.agents.values());order=list('M'*M+'G'*((M-pop['gamma'])//2)+'D'*((M-pop['delta'])//2));rng.shuffle(order)
    bs=[(i,j) for i,t in enumerate(order) if t=='M' for j in range(4)]
    olds=set(rng.sample(sorted(d.agents),k));remaining=set(d.agents)-olds;ds={};available=set(bs)
    # Prefer maximal compatible birth blocks for new daughter agents.
    while remaining:
        a=min(remaining);choices=[g for g in gs if a in g.values() and set(g.values())<=remaining and any(all((t,j) in available for j in g) for t in range(len(order)) if order[t]=='M')]
        if not choices:return None
        if rng.random()<.8:
            mx=max(map(len,choices));choices=[g for g in choices if len(g)==mx]
        g=rng.choice(choices);t=rng.choice([t for t in range(len(order)) if order[t]=='M' and all((t,j) in available for j in g)]);ds.update({a:(t,j) for j,a in g.items()});available-={(t,j) for j in g};remaining-=set(g.values())
    for a in sorted(olds):
        z=rng.choice(sorted(s for s in available if typ(s)==d.agents[a]));available.remove(z);ds[a]=z
    assign={sp:sorted(s for s in available if typ(s)==sp) for sp in ('gamma','delta')}
    for a in assign.values():rng.shuffle(a)
    donors=[ds[a] for a in sorted(olds)];return order,assign,ds,donors

def run():
    rng=random.Random(158018);d=target();stats=collections.Counter();rows=[];examples={};non=[];gs=daughter_groups(d)
    for M in (8,10,12,14):
        for k in (0,2,4,6,8,10,12):
            c=collections.Counter()
            for j in range(180):
                q=spec(d,M,k,rng,gs)
                if q is None:c['admission_failed']+=1;continue
                order,a,ds,donors=q;st,ev,m,o,old=donor_build(order,a,donors);dm={x:o[s] for x,s in ds.items()};z=solve_bi(st,ev,m,dm,d);status=z['status'];c[status]+=1;c.update(z['stats']);r=dict(M=M,older=k,order=order,assign=a,slots=ds,donor_slots=donors,result=z);examples.setdefault(status,r)
                if not status.startswith('reject_'):non.append(r)
            rows.append(dict(M=M,older=k,stats=dict(c)));stats.update(c);print(M,k,dict(c),flush=True)
    return dict(stats=dict(stats),rows=rows,examples=examples,nonrejections=non)

def controls():
    stats=collections.Counter();rows=[]
    for r in load('g155_reconverge.json')['rows']:
        root,st,ev,m,wrap=extract(r['witness']);z=solve_bi(st,ev,m,{},None);assert z['status'] in ('partial','native_connected','native_disconnected'),z
        q=solve_bi(st,ev,m,{},None,pin=root);assert q['status']=='native_connected',q
        stats[z['status']]+=1;stats['pinned_native']+=1;stats['native_steps']+=len(ev);stats.update(z['stats']);rows.append(dict(id=r.get('id'),status=z['status'],stats=z['stats'],pinned=q['status']))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    import sys
    if 'controls' in sys.argv:dump('g158_controls.json',controls());print(load('g158_controls.json')['stats'])
    else:dump('g158_search.json',run());print(load('g158_search.json')['stats'])
