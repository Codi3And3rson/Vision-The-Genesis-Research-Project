"""Small exact-frontier validation and native order-dependent defect witness."""
from g170_retained import *
from g170_dynamic import dynamic
from g170_audit import check

def run():
    rows=[];witness=None;stats=collections.Counter()
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);q=tuple(r['q']);h,_=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];full=[]
        while todo:
            m=todo.pop();c=h.counts(m);k=o.defect(m)
            if c==q:full.append(m)
            opts=[i for i,e in enumerate(h.events) if not m>>i&1 and c[e['rule']]<q[e['rule']] and e['closure']&~m==1<<i]
            for i in opts:
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
            if witness is None:
                for i,j in itertools.combinations(opts,2):
                    if c[h.events[i]['rule']]+1+(h.events[i]['rule']==h.events[j]['rule'])>q[h.events[i]['rule']]:continue
                    a=m|1<<i;b=m|1<<j;t=a|b
                    ki=o.defect(a)-k;kj=o.defect(t)-o.defect(b)
                    if ki!=kj:
                        u,tr,ids=h.replay(R,m);p=tuple(ids[x] for x in h.events[i]['pair']);z=tuple(ids[x] for x in h.events[j]['pair']);v,qa,ka=ledger_trace(u,[p,z]);w,qb,kb=ledger_trace(u,[z,p]);assert canon(v)==canon(w) and ka==kb
                        witness=dict(label=r['label'],state=u.state(),pairs=[p,z],defect_order_ab=[ki,ka-ki],defect_order_ba=[o.defect(b)-k,kb-(o.defect(b)-k)],total=ka,final=v.state());break
        # Compare every full ideal against every possible subideal. Check exact defect monotonicity
        # and motif feasibility at all subideals; they must not be pruned for this reachable target.
        bm=born_masks(h)
        for f in full:
            u,_,_=h.replay(R,f);K=o.defect(f);B=len(blocks(u));assert q==quota(R,u,K)
            for m in seen:
                if m&f!=m:continue
                c=h.counts(m);l=tuple(a-b for a,b in zip(q,c));k=o.defect(m);live=sum(not m&x for x in h.hits)+sum(bool(m&b) and not m&x for b,x in bm)
                assert 0<=K-k<=2*(l[1]+l[2]);assert live+l[0]-2*sum(l)+(K-k+1)//2<=B;stats['prefix_checks']+=1
            stats['full_ideals']+=1
        # Recover up to three distinct target topologies from complete native ideal enumeration.
        targets={};controls=[]
        for f in sorted(full):
            u,_,_=h.replay(R,f);K=o.defect(f);key=(K,canon(u))
            if key in targets:continue
            targets[key]=f
            if len(controls)<3:
                d=dynamic(R,u,K,10000);e=retained(R,u,K,10000);assert d['witness'] and e['witness']
                for z in (d,e):
                    v,c,k=ledger_trace(R,z['witness']['trace']);assert c==q and k==K and canon(v)==canon(u)
                controls.append(dict(mask=f,K=K,dynamic_nodes=d['stats']['nodes'],retained_nodes=e['stats']['nodes']));stats['target_controls']+=1
        rows.append(dict(label=r['label'],full=len(full),targets=len(targets),controls=controls))
    return dict(rows=rows,stats=dict(stats),order_witness=witness)
if __name__=='__main__':
    z=run();save('g170_pruning.json',z);print(z['stats'],bool(z['order_witness']))
