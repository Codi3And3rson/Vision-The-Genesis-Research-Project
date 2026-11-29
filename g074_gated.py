"""G-074: gated two-loop collector module and integration. Native rewrites only after initialization."""
from collections import Counter
from pathlib import Path
import json
from genesis_kernel import Universe,digest
from g064_recurrence import native_step,verify_mapping
from g066_exchange import loop,induced
ROOT=Path(__file__).resolve().parent

def world(n,integrated=False,control=None,cut=None,compact=True):
    u=Universe(capacity=24*n+20,fuel=30*n+10);edges=[];stages=[]
    roles=['core','collector']+(['source','release','authorization'] if integrated else [])
    ids={k:u.new_agent('gamma') for k in roles}
    def add(k='gamma'):return u.new_agent(k)
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    for a in ids.values():link(a,1,a,2)
    for i in range(n):
        t=add('delta');h=add();d=add('delta');a=add('delta');j=add();l=add() if not compact else None;r=add() if not compact else None;x=add('gamma' if integrated else 'delta')
        s=dict(t=t,h=h,d=d,a=a,j=j,l=l,r=r,x=x)
        link(t,1,h,0);link(h,2,d,0);link(d,2,a,0);link(a,1,j,0);
        if compact:link(a,2,j,1);link(j,2,x,0)
        else:link(a,2,l,1);link(j,1,l,0);link(j,2,r,0);link(r,2,x,0)
        if integrated:
            y=add('delta');z=add();e=add('delta');w=add();rec=add('delta');rc=add('delta');g=add();m=add('delta');at=add('delta');b=add()
            s.update(y=y,z=z,e=e,w=w,rec=rec,rc=rc,g=g,m=m,at=at,b=b)
            link(x,2,y,0);link(y,1,z,0);link(z,2,e,0);link(e,1,w,0);link(w,1,y,2);link(w,2,rec,0);link(rec,1,rc,0);link(rc,1,g,0);link(rc,2,m,1);link(g,2,at,0);link(at,1,b,0);link(t,2,b,1)
        else:
            b=add();m=add('delta');s.update(b=b,m=m);link(x,1,b,0);link(x,2,m,1);link(t,2,b,1)
        stages.append(s)
    for k,p in zip(roles,endpoints(stages[0],integrated)):link(ids[k],0,*p)
    for s,t in zip(stages,stages[1:]):
        link(s['b'],2,t['t'],0);link(s['d'],1,t['h'],1)
        if integrated:
            link(s['rec'],2,t['x'],1);link(s['e'],2,t['z'],1);link(s['at'],2,t['g'],1)
    def remove(p):
        i=next(i for i,e in enumerate(edges) if p in e);x,y=edges.pop(i);return y if p==x else x
    if control=='release_bypass':
        s=stages[0];edges.append((remove((s['j'],1)),remove((s['j'],2)))) if compact else edges.append((remove((s['l'],1)),remove((s['r'],2))))
    elif control=='continuation_bypass':
        assert n>=2;s=stages[0];edges.append((remove((s['b'],1)),remove((s['b'],2))))
    elif control=='swap_anchors':
        assert n==2;s,t=stages;aa=remove((s['m'],1));bb=remove((t['m'],1));edges.extend([((s['m'],1),bb),((t['m'],1),aa)])
    elif control is not None:raise ValueError(control)
    for i,(a,b) in enumerate(edges):
        if i!=cut:u.connect(a,b)
    return u,dict(roles=roles,ids=ids,stages=stages,edges=edges)

def endpoints(s,integrated):
    if s is None:return [None]*(5 if integrated else 2)
    return [(s['t'],0),(s['h'],1)]+([(s['x'],1),(s['z'],1),(s['g'],1)] if integrated else [])

def receipt(u,m):
    p=u.wires.get((m,1));return p[0] if p and p[1]==0 and loop(u,p[0]) and u.agents.get(m)=='delta' and all((m,i) not in u.wires for i in (0,2)) else None

def audit(n,integrated=False,control=None,cut=None,limit=10000,literal=False,compact=True):
    start,r=world(n,integrated,control,cut,compact);initial=start.state();original=set(start.agents);ss=r['stages'];roles=r['roles'];ids=[r['ids'][k] for k in roles];target=induced(start,ids) if cut is None else induced(world(n,integrated,compact=compact)[0],ids)
    memo={};examples={};peak=len(original);visits=0;steps=set()
    # event histories record exact native commutations and birth IDs; no role assignment by shape alone.
    def visit(u,events,receipts,bounds,flags,trace):
        nonlocal visits,peak
        visits+=1;peak=max(peak,len(u.agents));ev=dict(events);rr=dict(receipts);ff=set(flags);pairs=u.active_pairs()
        def born(i,k,offset=3):return ev.get((i,k),-100)+offset
        def role(i,k):return ids[roles.index(k)] if i==0 else born(i-1,{'core':'t','collector':'d','source':'rec','release':'e','authorization':'at'}[k],2 if k=='collector' else 3)
        def restored(i,k):return loop(u,role(i+1,k))
        def gone(*xs):return not(set(xs)&set(u.agents))
        def require(ok,i,msg):
            if not ok:ff.add((i,msg))
        for i,s in enumerate(ss):
            require(receipt(u,s['m'])==rr.get(i),i,'receipt_provenance_or_persistence')
            for p in pairs:
                pp=set(p)
                if s['t'] in pp:require(pp=={s['t'],role(i,'core')} and all(loop(u,role(i,k)) for k in roles) and (i==0 or i-1 in bounds),i,'input_before_boundary')
                if s['d'] in pp:require(pp=={s['d'],role(i,'collector')} and loop(u,role(i,'collector')) and restored(i,'core') and gone(s['h']),i,'collector_before_core')
                if s['a'] in pp:require(pp=={s['a'],born(i,'d')},i,'adapter_wrong_partner') # internal adapter explicitly may commute early
                if s['x'] in pp:require(pp=={s['x'],born(i,'a')} and loop(u,born(i,'a')) and restored(i,'core') and restored(i,'collector') and gone(s['j'],s['l'],s['r']),i,'external_receiver_before_ready')
                if integrated:
                    if s['y'] in pp:require(pp=={s['y'],role(i,'source')} and loop(u,role(i,'source')) and all(restored(i,k) for k in ('core','collector')) and gone(s['x']),i,'source_before_ready')
                    if s['e'] in pp:require(pp=={s['e'],role(i,'release')} and loop(u,role(i,'release')) and loop(u,born(i,'y')) and gone(s['z']),i,'release_before_ready')
                    if s['rec'] in pp:require(pp=={s['rec'],born(i,'y')} and loop(u,born(i,'y')) and restored(i,'release') and gone(s['w']),i,'receipt_receiver_before_release')
                    if s['rc'] in pp:require(pp=={s['rc'],born(i,'rec',2)} and gone(s['rec']),i,'receipt_trigger_wrong_partner')
                    if s['at'] in pp:require(pp=={s['at'],role(i,'authorization')} and loop(u,role(i,'authorization')) and all(restored(i,k) for k in roles[:-1]) and i in rr and gone(s['g']),i,'authorization_before_receipt')
        flags=tuple(sorted(ff));key=(digest(u.state()),events,receipts,bounds,flags)
        if not literal and key in memo:return memo[key]
        if (visits if literal else len(memo))>=limit:return Counter(node_bound=1)
        counts=Counter()
        if not pairs:
            steps.add(u.tick);final=[role(n,k) for k in roles];outside={s['m'] for s in ss}|set(rr.values());good=(len(rr)==n and len(bounds)==n and set(u.agents)==outside|set(final) and not(set(final)&original) and all(loop(u,a) and (a,0) not in u.wires for a in final) and verify_mapping(target,induced(u,final),dict(zip(ids,final))))
            label='strict' if good and not flags else 'terminal_only' if good else 'terminal_reject';counts[label]=1;examples.setdefault(label,dict(trace=trace,terminal=u.state(),events=events,receipts=receipts,bounds=bounds,flags=flags,final=final))
        elif not u.fuel:counts['fuel_bound']=1
        else:
            for p in pairs:
                if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:counts['capacity_bound']+=1;continue
                ee=dict(ev);pp=set(p)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    for i,s in enumerate(ss):
                        for k in (('t','d','a','y','e','rec','rc','at') if integrated else ('t','d','a','x')):
                            if s[k] in pp:ee[i,k]=u.next_id
                v=Universe.from_state(u.state());entry=native_step(v,p);newflags=set(flags);newrr=dict(rr);newbounds=set(bounds)
                def newrole(i,k):return ee.get((i,{'core':'t','collector':'d','source':'rec','release':'e','authorization':'at'}[k]),-100)+(2 if k=='collector' else 3)
                for i,s in enumerate(ss):
                    new=receipt(v,s['m']);old=receipt(u,s['m']);base=ee.get((i,'rc' if integrated else 'x'),-100)
                    if new is not None and new!=old:
                        if new==base+3 and pp=={base,base+1} and new not in original and i not in newrr:newrr[i]=new
                        else:newflags.add((i,'wrong_receipt_birth'))
                    if i not in newbounds and s['b'] not in v.agents and (integrated or (i,'x') in ee and not ({ee[i,'x'],ee[i,'x']+1}&set(v.agents))) and all(loop(v,newrole(i,k)) for k in roles):
                        newids=[newrole(i,k) for k in roles];nexts=ss[i+1] if i+1<n else None
                        if i not in newrr or any(a in v.agents for a in [role(i,k) for k in roles]) or not verify_mapping(target,induced(v,newids),dict(zip(ids,newids))) or any(v.wires.get((a,0))!=b for a,b in zip(newids,endpoints(nexts,integrated))):newflags.add((i,'bad_boundary'))
                        newbounds.add(i)
                counts.update(visit(v,tuple(sorted(ee.items())),tuple(sorted(newrr.items())),tuple(sorted(newbounds)),tuple(sorted(newflags)),trace+[entry]))
        if not literal:memo[key]=counts
        return counts
    counts=visit(start,(),(),(),(),[])
    return dict(n=n,integrated=integrated,compact=compact,control=control,cut=cut,initial=initial,roles=r,counts=dict(counts),states=len(memo),visits=visits,peak=peak,steps=sorted(steps),examples=examples)

if __name__=='__main__':
    for b in (False,True):
        for n in (1,2,4,8,16):
            a=audit(n,b);print(b,n,a['counts'],a['states'],a['steps'],flush=True)
            if 'strict' not in a['counts']:print(next(iter(a['examples'].values()))['flags'],flush=True);break

def experiment():
    data=dict(baseline=[audit(n,b) for b in (False,True) for n in (1,2,4,8,16)],relay_variant=[audit(n,b,compact=False) for b in (False,True) for n in (1,2,16)],controls=[audit(2,b,c,limit=2000) for b in (False,True) for c in ('release_bypass','continuation_bypass','swap_anchors')],cuts=[audit(n,b,cut=i,limit=2000) for b,n in ((False,2),(True,1)) for i in range(len(world(n,b)[1]['edges']))])
    (ROOT/'g074_results.json').write_text(json.dumps(data,indent=2)+'\n')
    for k in ('baseline','relay_variant','controls'):
        for a in data[k]:print(k,a['integrated'],a['n'],a['control'],a['counts'],a['states'],a['steps'],flush=True)
    for b in (False,True):
        xs=[a for a in data['cuts'] if a['integrated']==b];print('cuts',b,len(xs),sum((Counter(a['counts']) for a in xs),Counter()),[(a['cut'],a['counts']) for a in xs if 'strict' in a['counts']],flush=True)
    return data
