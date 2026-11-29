"""Independent witness replay and complete terminal graph comparisons."""
from g106_macro import *
from g095_cycle_growth import directed_cycle
from g064_recurrence import matchings
from itertools import product

def complete(u,macro=False,limit=10000):
    v=clone(u);peak=len(v.agents);c=Counter()
    def norm(v):
        if not macro:return v
        r=normalize(v,steps=4096,pop=8192);assert r['status']=='mixed_normal';c['mixed_steps']+=len(r['pairs']);return clone(r['terminal'])
    v=norm(v);peak=max(peak,len(v.agents));q=[v];keys={canon(v)};terminal=set();i=0
    while i<len(q):
        if i>=limit:return dict(status='budget',states=len(q),peak=peak,**c)
        v=q[i];i+=1;ps=v.active_pairs()
        if not ps:terminal.add(canon(v))
        for p in ps:
            w=clone(v);w.rewrite(*p);w=norm(w);peak=max(peak,len(w.agents));c['edges']+=1;k=canon(w)
            if k not in keys:keys.add(k);q.append(w)
    assert len(terminal)==1
    return dict(status='closed',states=len(q),peak=peak,normal=repr(next(iter(terminal))),**c)

def verify_rows():
    retry={(r['n'],r['index']):r for r in read('g106_retry.json')};stats=Counter();hist=Counter();examples=[]
    for mode in ('small','inherited','6','8','10','12'):
        for i,r in enumerate(read(f'g106_{mode}.json')['rows']):
            r=retry.get((int(mode),i),r) if mode.isdigit() else r
            u=clone(r['initial']);v=clone(u);stats['rows']+=1;old=bool(directed_cycle(u));new=bool(mixed_cycle(u));stats['initial_flow']+=new;stats['initial_old_cycle']+=old;assert not old or new
            if new and not old:stats['new_immediate']+=1
            for p in r['prefix']:
                assert tuple(p) in v.active_pairs();v.rewrite(*p);stats['prefix_rewrites']+=1
            assert canon(v)==canon(clone(r['terminal']));assert v.agents==clone(r['terminal']).agents and v.wires==clone(r['terminal']).wires
            if r['status']=='terminal':assert not v.active_pairs();stats['terminal']+=1
            elif r['status']=='flow_growth':
                cy=r['cycle'];cycle_check(v,[(tuple(p),tuple(q)) for p,q in cy]);hist[len(cy)]+=1;n=len(v.agents);L=len(cy);stats['flow_growth']+=1;stats['new_at_witness']+=not bool(directed_cycle(v))
                if len(examples)<8 and not directed_cycle(v) and L>2:examples.append(dict(mode=mode,index=i,initial=r['initial'],prefix=r['prefix'],cycle=cy,terminal=v.state()))
                rounds=64 if mode=='inherited' else 8
                for _ in range(rounds):cy,_=cycle_step(v,cy);assert len(cy)==L
                assert len(v.agents)==n+2*rounds;stats['flow_rewrites']+=rounds
            else:raise AssertionError(r['status'])
    return dict(stats=dict(stats),cycle_lengths=dict(hist),examples=examples)

def local():
    stats=Counter();hist=Counter()
    for n in (2,3,4):
        for u in enumerate_small(n):
            if 'epsilon' in u.agents.values():continue
            stats['graphs']+=1;I=inversion(u)
            if I is None:
                stats['cycle']+=1
                for p in mixed_pairs(u):
                    v=clone(u);v.rewrite(*p);assert mixed_cycle(v);stats['cycle_preserved']+=1
                v=clone(u);c=mixed_cycle(v)
                for _ in range(4):c,_=cycle_step(v,c);stats['cycle_steps']+=1
            else:
                stats['acyclic_after_removal']+=1
                # literal check where no monochrome cycles (literal traversal also checks reachable cycles).
                out,inc=directed(u);deg={a:len(inc[a]) for a in u.agents};todo=[a for a in deg if not deg[a]];k=0
                while todo:
                    a=todo.pop();k+=1
                    for _,q in out[a]:
                        deg[q[0]]-=1
                        if deg[q[0]]==0:todo.append(q[0])
                if k==len(u.agents):assert literal_inversion(u)[0]==I;stats['literal_paths']+=1
                for p in mixed_pairs(u):
                    v=clone(u);v.rewrite(*p);J=inversion(v);assert J is not None and J<I;stats['decrease']+=1;hist[I-J]+=1
    return dict(stats=dict(stats),decrease_hist=dict(hist))

def closures():
    rows=[];stats=Counter()
    # Complete small terminal family; exact comparison without capacity blocking.
    for i,r in enumerate(read('g106_small.json')['rows']):
        if r['status']!='terminal':continue
        u=clone(r['initial']);a=complete(u,False);b=complete(u,True);assert a['status']==b['status']=='closed' and a['peak']==b['peak'] and a['normal']==b['normal'];stats['graphs']+=1
        for k,x in [('full',a),('macro',b)]:stats[k+'_states']+=x['states'];stats[k+'_edges']+=x.get('edges',0)
        stats['max_peak']=max(stats['max_peak'],a['peak']);rows.append(dict(index=i,full={k:v for k,v in a.items() if k!='normal'},macro={k:v for k,v in b.items() if k!='normal'}))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    import sys
    fn={'rows':verify_rows,'local':local,'closures':closures}[sys.argv[1]];r=fn();write('g106_validation_'+sys.argv[1]+'.json',r);print(sys.argv[1],r['stats'],flush=True)
