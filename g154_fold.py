"""Binary reflection of epsilon-capped nets. A quotient epsilon is a reflected
boundary, not a native agent. Lift a trace by paired binary steps and twin
annihilation; epsilon-epsilon events disappear. The native kernel is unchanged.
"""
from genesis_kernel import Universe
from g143_guard import clone,wires
from pathlib import Path
import json,collections

def port(q,side,ids,v):
    a,i=q;return ids[a][side],3-i if side and i and v.agents[a]=='gamma' else i

def predicted(v,ids):
    a={k:s for x,s in v.agents.items() if s!='epsilon' for k in ids[x]};es=set()
    for x,y in wires(v):
        sx,sy=v.agents[x[0]],v.agents[y[0]]
        if sx==sy=='epsilon':continue
        if sx=='epsilon' or sy=='epsilon':
            q=y if sx=='epsilon' else x
            es.add(tuple(sorted((port(q,0,ids,v),port(q,1,ids,v)))))
        else:
            for i in (0,1):es.add(tuple(sorted((port(x,i,ids,v),port(y,i,ids,v)))))
    return a,es

def fold(v):
    u=Universe(capacity=20000,fuel=1000000);ids={a:tuple(u.new_agent(s) for _ in range(2)) for a,s in sorted(v.agents.items()) if s!='epsilon'}
    agents,es=predicted(v,ids);assert agents==u.agents
    for x,y in sorted(es):u.connect(x,y)
    u.validate();return u,ids

def lift(initial,trace,record=True):
    v=clone(initial);u,ids=fold(v);root=u.state();out=[];peak=len(u.agents);hist=collections.Counter();counts=collections.Counter();checks=0
    for pair in trace:
        x,y=pair;s,t=v.agents[x],v.agents[y];n=v.next_id
        def step(q):
            nonlocal peak
            q=tuple(sorted(q));assert q in u.active_pairs();start=u.next_id;rule=u.rewrite(*q);hist[rule]+=1;out.append(q);peak=max(peak,len(u.agents));return list(range(start,u.next_id))
        if s==t=='epsilon':counts['epsilon_pair']+=1
        elif 'epsilon' in (s,t):
            a=x if s!='epsilon' else y;assert not step(ids.pop(a));counts['cap_erasure']+=1
        else:
            aa,bb=ids.pop(x),ids.pop(y);b0=step((aa[0],bb[0]));b1=step((aa[1],bb[1]));counts['binary']+=1
            if s!=t:
                assert len(b0)==len(b1)==4
                # Gamma auxiliary reflection swaps the two delta newborns;
                # gamma newborns retain order and have reversed aux ports.
                for i,j in enumerate((1,0,2,3)):ids[n+i]=(b0[i],b1[j])
            else:assert not b0 and not b1
        v.rewrite(*pair);a,es=predicted(v,ids);assert a==u.agents and es==set(wires(u));checks+=1
        assert len(u.agents)==2*sum(s!='epsilon' for s in v.agents.values())
    assert len(out)==2*counts['binary']+counts['cap_erasure']
    return dict(root=root,trace=out,final=u.state(),quotient_final=v.state(),checks=checks,peak=peak,hist=dict(hist),counts=dict(counts),native_steps=len(out))

def main():
    z=json.loads(Path('g151_erasure.json').read_text())['rows'];rows=[]
    for i,r in enumerate(z):
        for order in ('reference','alternate'):
            a=lift(r['capped'],r[order]['trace']);assert not a['final']['agents'] and not a['quotient_final']['agents'];a.update(index=i,order=order,parent=r['parent']);rows.append(a)
        if i%50==0:print('lift',i,len(rows),flush=True)
    # Repeat for all admitted retiring stages in G152, including alternative matchings.
    stages=[]
    for i,r in enumerate(json.loads(Path('g152_cascade.json').read_text())['rows']):
        for j,s in enumerate(r['stages']):
            a=lift(s['projection'],s['normalization']['trace']);assert not a['final']['agents'];a.update(cascade=i,stage=j,branch=s['input']);stages.append(a)
    Path('g154_fold.json').write_text(json.dumps(dict(erasure=rows,stages=stages),indent=2)+'\n');print('fold',len(rows),len(stages),sum(a['native_steps'] for a in rows+stages),flush=True)
if __name__=='__main__':main()
