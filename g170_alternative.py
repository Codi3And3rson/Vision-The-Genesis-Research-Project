"""Alternative first separations sampled from known causal ideals and quota universes."""
from g170_dynamic import *

def original_mask(P,trace,h):
    u=clone(P);idx={e['pair']:i for i,e in enumerate(h.events)};ids={a:a for a in u.agents};m=0
    for p in trace:
        i=idx[tuple(sorted(ids[a] for a in p))];e=h.events[i];assert e['closure']&~m==1<<i;m|=1<<i;n=u.next_id;u.rewrite(*p);ids.update(zip(range(n,u.next_id),e['born']))
    return m

def run():
    rng=random.Random(170002);known=certified();rows=[]
    for r in load('g168_repair.json')['rows']:
        P=clone(r['root']);U,q,K=ledger_trace(P,r['split_trace']);h,b=quota_wave(P,q);o=Paths(P,h);orig=original_mask(P,r['split_trace'],h);ref=canon(clone(r['remainder']));stats=collections.Counter();unique={};checked={}
        for j in range(80):
            m=0;u=clone(P);ids={a:a for a in P.agents};trace=[];mode='same_ideal' if j<40 else 'quota_sample';stats[mode]+=1
            for _ in range(sum(q)):
                c=h.counts(m);opts=[i for i,e in enumerate(h.events) if not m>>i&1 and c[e['rule']]<q[e['rule']] and e['closure']&~m==1<<i and (mode!='same_ideal' or orig>>i&1)]
                if not opts:break
                preferred=[i for i in opts if orig>>i&1];i=rng.choice(preferred if preferred and mode=='quota_sample' and rng.random()<0.75 else opts);e=h.events[i];p=tuple(ids[a] for a in e['pair']);n=u.next_id;u.rewrite(*p);ids.update(zip(e['born'],range(n,u.next_id)));m|=1<<i;trace.append(p);stats['native_steps']+=1
                cs=components(u)
                if len(cs)==1:continue
                assert len(cs)==2;stats['splits']+=1;stats[mode+'_splits']+=1
                assert o.potential(m)==phi(u);D,R=[local(u,x) for x in sorted(cs,key=len)];key=(canon(D),canon(R));stats['original_remainder']+=key[1]==ref
                if key in checked:stats['repeat_topology']+=1;break
                checked[key]=True;stats['distinct_splits']+=1;w=clone(D);dt=[];hit=False
                for wave in range(17):
                    if canon(w) in known:hit=True;break
                    ps=w.active_pairs()
                    if not ps or len(w.agents)>128 or wave==16:break
                    for pp in ps:w.rewrite(*pp);dt.append(pp)
                if hit:
                    stats['certified_daughters']+=1;stats['novel_remainders']+=key[1]!=ref
                    if key[1]!=ref and len(unique)<8:
                        repairs=[]
                        for k in (0,1,2):
                            qq=quota(R,P,k)
                            if min(qq)<0:repairs.append(dict(K=k,q=qq,status='invalid_quota'));continue
                            if len(blocks(R))+qq[0]-2*sum(qq)+(k+1)//2>len(blocks(P)):repairs.append(dict(K=k,q=qq,status='motif_excluded'));continue
                            z=dynamic(R,P,k,5000);repairs.append(dict(K=k,q=qq,status='witness' if z['witness'] else 'closed_negative' if z['complete'] else 'capped',result=z))
                        unique[key]=dict(mode=mode,mask=m,trace=trace,split=u.state(),daughter=D.state(),remainder=R.state(),daughter_trace=dt,daughter_final=w.state(),repairs=repairs)
                break
            else:pass
        rows.append(dict(label=r['label'],stats=dict(stats),alternatives=list(unique.values())));print(r['label'],dict(stats),len(unique),flush=True)
        save('g170_alternatives.json',dict(rows=rows,seed=170002))
    return dict(rows=rows,seed=170002)
if __name__=='__main__':run()
