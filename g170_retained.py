"""Dynamic cover of original and newly born squares; exact defect oracle."""
from g170_frontier import *

def retained(R,P,K,cap=300000):
    q=quota(R,P,K);h,blocked=quota_wave(R,q);o=Paths(R,h);B=len(blocks(P));target=canon(P);squares=[(0,x) for x in h.hits]+born_masks(h);stats=collections.Counter();seen=set();cache={};complete=True;witness=None
    def info(m):
        if m not in cache:
            left=tuple(a-b for a,b in zip(q,h.counts(m)));k=o.defect(m);live=tuple(i for i,(b,x) in enumerate(squares) if m&b==b and not m&x)
            why=None
            if k>K or K-k>2*(left[1]+left[2]):why='defect'
            elif len(live)+left[0]-2*sum(left)+(K-k+1)//2>B:why='motif'
            cache[m]=(left,k,live,why);stats['oracle_calls']+=1
        return cache[m]
    def rec(m,skip):
        nonlocal complete,witness
        if not complete or witness:return
        left,k,live,why=info(m)
        if skip & ~sum(1<<i for i in live):stats['retained_rejected']+=1;return
        key=(m,skip)
        if key in seen:stats['memo']+=1;return
        if len(seen)>=cap:complete=False;stats['cap']+=1;return
        seen.add(key);stats['nodes']+=1
        if why:stats[why+'_pruned']+=1;return
        if not sum(left):
            stats['ledger_endpoints']+=1;u,tr,_=h.replay(R,m);assert phi(u)==o.potential(m)
            if len(blocks(u))!=B:stats['actual_motif_rejected']+=1;return
            stats['topology_checked']+=1
            if canon(u)==target:witness=dict(mask=m,trace=tr,final=u.state())
            return
        mandatory=[i for i in live if not skip>>i&1]
        if len(live)>B and mandatory:
            # A valid completion either consumes this square or retains it as one of B survivors.
            choices=[]
            for i in mandatory:
                opts=set()
                for j in bits(squares[i][1]):
                    nm=m|h.events[j]['closure']
                    if all(a<=b for a,b in zip(h.counts(nm),q)) and not any(nm&squares[z][1] for z in bits(skip)):opts.add(nm)
                choices.append((len(opts),i,opts))
            _,i,opts=min(choices,key=lambda x:(x[0],x[1]));stats['square_branch']+=1
            for nm in sorted(opts,key=lambda x:(x.bit_count(),x)):
                rec(nm,skip)
                if not complete or witness:return
            if skip.bit_count()<B:rec(m,skip|1<<i)
        else:
            stats['event_branch']+=1
            for i,e in enumerate(h.events):
                if m>>i&1 or not left[e['rule']] or e['closure']&~m!=1<<i:continue
                rec(m|1<<i,skip)
                if not complete or witness:return
    rec(0,0)
    return dict(K=K,q=q,events=len(h.events),waves=len(h.ends),blocked=blocked,path_terms=len(o.wire_terms),potential_terms=len(o.terms),cap=cap,complete=complete,stats=dict(stats),witness=witness)

if __name__=='__main__':
    import sys
    cap=int(sys.argv[1]) if len(sys.argv)>1 else 300000;rows=[]
    r=load('g168_repair.json')['rows'][0]
    for K in (1,2,3,4):
        z=retained(clone(r['remainder']),clone(r['root']),K,cap);z['label']=r['label'];rows.append(z);print(z['label'],K,z['complete'],z['stats'],flush=True);save('g170_retained.json',dict(rows=rows))
