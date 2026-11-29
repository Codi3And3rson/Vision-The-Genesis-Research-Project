"""Delta feedback substitution: verify linked cover and bounded return search."""
from g186_transducer import *
from g180_research import verify_cover

def run():
    rng=random.Random(186901);target=Universe.from_state(read('g185_closure.json')['target']);rows=[];seen=set()
    for ng in (1,2,3):
        for nd in (1,2,3):
            for variant in (0,1):
                gs,gp=random_payload(rng,ng);ds,_=random_payload(rng,nd);G,gr=payload(gs,gp);D,dr=payload(ds,[(0,nd)]);D.agents={a:'delta' if s=='gamma' else s for a,s in D.agents.items()};D.validate()
                u,_,_,_,_,gm,dm=prepare_from_payloads(G,gr,D,dr);initial=u.state();key=canon(u)
                if key in seen:continue
                seen.add(key);trace=[];at=u.next_id;assert u.rewrite(1,2)=='gamma-delta';trace.append([1,2]);p,q,r,s=range(at,at+4)
                for T,tr,tm,ctrl,kind in ((G,gr,gm,q,'delta'),(D,dr,dm,s,'gamma')):
                    w,roots,c=copy_net(T,tr,1,'min',0,kind)
                    if kind=='gamma':verify_cover(T,tr,w,roots);assert len(rooted(w,roots[0])[1])==len(w.agents)==2*len(D.agents)
                    v=Universe.from_state(c['initial']);mp=dict(tm);mp[max(v.agents)]=ctrl
                    for a,b in c['trace']:
                        sa=v.next_id;sb=u.next_id;rule=v.rewrite(a,b);pair=[mp[a],mp[b]];assert u.rewrite(*pair)==rule;trace.append(pair);mp.update(zip(range(sa,v.next_id),range(sb,u.next_id)))
                assert len(components(u))==1 and not free(u)
                P=Universe.from_state(initial);res=exhaustive(P,target,depth=8,cap=1000);rows.append(dict(initial=initial,trace=trace,final=u.state(),search=res));print(ng,nd,variant,res['status'],res['stats'],flush=True)
    return dict(rows=rows)
if __name__=='__main__':
    z=run();open('g186_feedback.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
