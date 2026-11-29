"""G-086: shared regenerative cleaner/collector service. Only initialization writes wiring."""
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe
from g064_recurrence import native_step, verify_mapping
from g066_exchange import induced
from g084_later import loop, receipt_shape
ROOT=Path(__file__).resolve().parent
ROLES=('core','collector','source','release','authorization')
KINDS=('delta','gamma','gamma','gamma','gamma')
EVENTS=('t','h','clean','k','y','e','rec','rc','at')
BIRTH={'core':('h',0),'collector':('k',3),'source':('rec',3),'release':('e',3),'authorization':('at',3)}

def endpoints(s):
    return [(s['t'],0),(s['h'],2),(s['x'],1),(s['z'],1),(s['g'],1)] if s else [None]*5

def world(n,cut=None,control=None,mutation=None):
    assert n>=1
    u=Universe(capacity=28*n+24,fuel=36*n+12);edges=[];ss=[]
    ids=dict(zip(ROLES,[u.new_agent(k) for k in KINDS]))
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    for a in ids.values():link(a,1,a,2)
    for i in range(n):
        names='t h c v f k j x y z e w rec rc g m at b'.split()
        kinds='gamma gamma delta gamma gamma delta gamma gamma delta gamma delta gamma delta delta gamma delta delta gamma'.split()
        s=dict(zip(names,[u.new_agent(k) for k in kinds]));ss.append(s)
        def l(a,p,b,q):link(s[a],p,s[b],q)
        # G084 core with persistent collector at h:2 instead of disposable delta cleaner.
        l('t',1,'h',0);l('t',2,'c',0)
        l('c',2,'v',0);l('c',1,'f',0);l('v',2,'f',2);l('v',1,'k',0);l('f',1,'j',1)
        # Cleaner produces carrier and collector intermediate; k and j gate reception.
        l('k',1,'j',0);l('j',2,'x',0)
        # G074 downstream service and nested receipt.
        l('x',2,'y',0);l('y',1,'z',0);l('z',2,'e',0);l('e',1,'w',0)
        l('w',1,'y',2);l('w',2,'rec',0);l('rec',1,'rc',0);l('rc',1,'g',0)
        l('rc',2,'m',1);l('g',2,'at',0);l('at',1,'b',0);l('h',1,'b',1)
    for role,p in zip(ROLES,endpoints(ss[0])):link(ids[role],0,*p)
    for s,z in zip(ss,ss[1:]):
        link(s['b'],2,z['t'],0);link(s['k'],2,z['h'],2);link(s['rec'],2,z['x'],1)
        link(s['e'],2,z['z'],1);link(s['at'],2,z['g'],1)
    def remove(p):
        edge=next(e for e in edges if p in e);edges.remove(edge);return edge[1] if p==edge[0] else edge[0]
    def switch(p,q):
        a,b=remove(p),remove(q);edges.extend([(p,b),(q,a)])
    s=ss[0]
    if control=='carrier_bypass':
        edges.append((remove((s['j'],1)),remove((s['j'],2))))
    elif control=='release_bypass':edges.append((remove((s['w'],1)),remove((s['w'],2))))
    elif control=='continuation_bypass':edges.append((remove((s['b'],1)),remove((s['b'],2))))
    elif control=='swap_anchors':switch((s['rc'],2),(ss[1]['rc'],2))
    elif control:raise ValueError(control)
    if mutation:
        gone,joins=mutation
        edges=[(a,b) for a,b in edges if a[0] not in gone and b[0] not in gone]
        for a in gone:del u.agents[a]
        edges.extend(joins)
    for i,(a,b) in enumerate(edges):
        if i!=cut:u.connect(a,b)
    return u,dict(ids=ids,stages=ss,edges=edges)

def audit(n,cut=None,control=None,mutation=None,limit=20000,literal=False,trace=True):
    start,m=world(n,cut,control,mutation);ss=m['stages'];ids=m['ids'];memo={};examples={};visits=0;peak=len(start.agents)
    target=induced(world(n)[0],list(ids.values()))
    def visit(u,events,received,records,history):
        nonlocal visits,peak
        key=(tuple(sorted(u.agents.items())),tuple(sorted(u.wires.items())),u.next_id,u.tick,u.fuel,events,received,records)
        if not literal and key in memo:return memo[key]
        if visits>=limit:return Counter(node_bound=1)
        visits+=1;peak=max(peak,len(u.agents));ev=dict(events);rr=dict(records);ps=u.active_pairs();error=None
        def b(i,k,offset=0):return ev.get((i,k),-100)+offset
        def role(i,k):return ids[k] if i==0 else b(i-1,*BIRTH[k])
        def ready(i,k):return loop(u,role(i,k),KINDS[ROLES.index(k)])
        def gone(*xs):return not set(xs)&u.agents.keys()
        def core_done(i):
            s=ss[i];return ready(i+1,'core') and b(i,'h')>b(i,'t')+3 and gone(role(i,'core'),s['t'],s['h'],s['c'],s['v'],s['f'],*[b(i,'t',j) for j in range(4)],*[b(i,'h',j) for j in (1,2,3)])
        def receipt(i):return rr.get(i)==b(i,'rc',3) and receipt_shape(u,ss[i]['m'])==rr.get(i)
        def boundary(i):
            new=[role(i+1,k) for k in ROLES];nxt=ss[i+1] if i+1<n else None
            return core_done(i) and b(i,'clean')>b(i,'h')+3 and b(i,'k')>b(i,'clean')+3 and i in received and receipt(i) and all(ready(i+1,k) for k in ROLES) and gone(*[role(i,k) for k in ROLES],*[a for k,a in ss[i].items() if k!='m']) and verify_mapping(target,induced(u,new),dict(zip(ids.values(),new))) and all(u.wires.get((a,0))==p for a,p in zip(new,endpoints(nxt)))
        for i,s in enumerate(ss):
            if receipt_shape(u,s['m'])!=rr.get(i):error='receipt_provenance_or_persistence'
            for p in ps:
                pp=set(p)
                def req(k,ok,msg):
                    nonlocal error
                    if s[k] in pp and not ok:error=msg
                req('t',pp=={s['t'],role(i,'core')} and all(ready(i,k) for k in ROLES) and (i==0 or boundary(i-1)),'input_before_boundary')
                req('h',pp=={s['h'],b(i,'t')},'second_generation_wrong_parent')
                if role(i,'collector') in pp and not (pp=={role(i,'collector'),b(i,'h',1)} and ready(i,'collector')):error='cleaner_wrong_partner'
                req('k',pp=={s['k'],b(i,'clean',2)},'collector_branch_wrong_partner')
                req('x',pp=={s['x'],b(i,'clean',3)} and loop(u,b(i,'clean',3),'gamma') and core_done(i) and ready(i+1,'collector') and gone(s['j'],b(i,'clean'),b(i,'clean',1),b(i,'clean',2),b(i,'k'),b(i,'k',1),b(i,'k',2)),'intermediate_receiver_before_ready')
                req('y',pp=={s['y'],role(i,'source')} and ready(i,'source') and core_done(i) and ready(i+1,'collector') and i in received,'source_before_reception')
                req('e',pp=={s['e'],role(i,'release')} and ready(i,'release') and loop(u,b(i,'y',3),'gamma') and gone(s['z']),'release_before_ready')
                req('rec',pp=={s['rec'],b(i,'y',3)} and loop(u,b(i,'y',3),'gamma') and ready(i+1,'release') and gone(s['w']),'receipt_receiver_before_release')
                req('rc',pp=={s['rc'],b(i,'rec',2)},'receipt_trigger_wrong_partner')
                req('at',pp=={s['at'],role(i,'authorization')} and ready(i,'authorization') and all(ready(i+1,k) for k in ROLES[:-1]) and receipt(i) and gone(s['g']),'authorization_before_receipt')
        if error:label='unsafe';out=Counter(unsafe=1)
        elif not ps:
            final={role(n,k) for k in ROLES}|{s['m'] for s in ss}|set(rr.values())
            good=len(ev)==n*len(EVENTS) and len(received)==len(rr)==n and set(u.agents)==final and boundary(n-1) and all(receipt(i) for i in range(n))
            label='strict' if good else 'terminal_reject';out=Counter({label:1})
        elif not u.fuel:label='fuel_bound';out=Counter(fuel_bound=1)
        else:
            label=None;out=Counter()
            for p in ps:
                ee=dict(ev);rc=dict(rr);received2=set(received)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    if len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                    for i,s in enumerate(ss):
                        for k in EVENTS:
                            if k!='clean' and s[k] in p:ee[i,k]=u.next_id
                            if k=='clean' and role(i,'collector') in p:ee[i,k]=u.next_id
                for i,s in enumerate(ss):
                    if s['x'] in p:received2.add(i)
                v=Universe.from_state(u.state());step=native_step(v,p) if trace else v.rewrite(*p);hist=history+[step] if trace else []
                invalid=False
                for i,s in enumerate(ss):
                    old,new=receipt_shape(u,s['m']),receipt_shape(v,s['m'])
                    if new is not None and new!=old:
                        base=ee.get((i,'rc'),-100)
                        if new==base+3 and set(p)=={base,base+1} and i not in rc:rc[i]=new
                        else:invalid=True
                    if old is not None and new!=old:invalid=True
                if invalid:out['unsafe']+=1;examples.setdefault('unsafe',dict(error='receipt_birth_or_persistence',trace=hist,state=v.state()));continue
                out.update(visit(v,tuple(sorted(ee.items())),tuple(sorted(received2)),tuple(sorted(rc.items())),hist))
        if label and trace:examples.setdefault(label,dict(error=error,trace=history,state=u.state(),events=events,received=received,receipts=records,enabled=ps))
        if not literal:memo[key]=out
        return out
    counts=visit(start,(),(),(),[])
    return dict(n=n,cut=cut,control=control,mutation=mutation,initial=start.state(),metadata=m,counts=dict(counts),states=visits,peak=peak,examples=examples)

if __name__=='__main__':
    for n in (1,2,4,8,16):
        a=audit(n);print(n,a['counts'],a['states'],a['peak'],flush=True)
        if a['counts'].get('unsafe') or not a['counts'].get('strict'):print(a['examples'].keys(),[(k,v.get('error'),v.get('enabled'),v['state']['tick']) for k,v in a['examples'].items()]);break
