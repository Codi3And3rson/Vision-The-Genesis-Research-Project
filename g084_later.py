"""G-084 later-generation delta with native two-channel completion.
All topology construction happens before execution; audits observe only.
"""
from collections import Counter
from pathlib import Path
import json
from genesis_kernel import Universe
from g064_recurrence import native_step,verify_mapping
from g066_exchange import induced
ROOT=Path(__file__).resolve().parent

def loop(u,a,kind):
    return u.agents.get(a)==kind and u.wires.get((a,1))==(a,2)

def receipt_shape(u,m):
    p=u.wires.get((m,1))
    return p[0] if p and p[1]==0 and loop(u,p[0],'gamma') and u.agents.get(m)=='delta' and all((m,i) not in u.wires for i in (0,2)) else None

def world(n,carrier=False,cut=None,bypass=False,record=False):
    assert n>0 and (carrier or not record)
    u=Universe(capacity=20*n+16,fuel=26*n+8);edges=[];stages=[]
    def add(k):return u.new_agent(k)
    def link(a,p,b,q):edges.append(((a,p),(b,q)))
    core=add('delta');link(core,1,core,2)
    source=add('gamma') if carrier else None
    if carrier:link(source,1,source,2)
    for i in range(n):
        t,h,c,d,e,f=[add(k) for k in ('gamma','gamma','delta','delta','gamma','gamma')]
        s=dict(t=t,h=h,c=c,d=d,e=e,f=f);stages.append(s)
        link(t,1,h,0);link(t,2,c,0);link(h,2,d,0);link(d,1,d,2)
        link(c,2,e,0);link(c,1,f,0);link(e,2,f,2)
        if carrier:
            y,a,j,x=[add(k) for k in ('delta','delta','gamma','delta' if record else 'gamma')];s.update(y=y,a=a,j=j,x=x)
            link(f,1,y,0);link(y,1,a,0);link(a,1,j,0);link(a,2,j,1)
            if record:
                b,rc,g,m=[add(k) for k in ('gamma','delta','gamma','delta')];s.update(b=b,rc=rc,g=g,m=m)
                link(y,2,b,0);link(j,2,b,1);link(b,2,x,0);link(x,1,rc,0);link(rc,1,g,0);link(rc,2,m,1);link(h,1,g,1)
            else:link(j,2,x,0);link(h,1,x,1)
        else:link(h,1,e,1)
    link(core,0,stages[0]['t'],0)
    if carrier:link(source,0,stages[0]['e'],1)
    for s,z in zip(stages,stages[1:]):
        link(s['g'] if record else s['x'] if carrier else s['f'],2 if carrier else 1,z['t'],0)
        if carrier:link(s['x'] if record else s['y'],2,z['e'],1)
    def remove(p):
        edge=next(e for e in edges if p in e);edges.remove(edge);return edge[1] if edge[0]==p else edge[0]
    if bypass is True:
        assert n>=2
        s=stages[0];z=stages[1];p=(s['h'],1);q=(z['t'],0)
        a,b=remove(p),remove(q);edges.extend([(p,q),(a,b)])
    elif bypass=='source':
        assert carrier
        s=stages[0];p,q=(s['e'],1),(s['f'],1)
        a,b=remove(p),remove(q);edges.extend([(a,b),(p,q)])
    elif bypass=='release':
        assert carrier and not record
        s=stages[0];p,q=(s['a'],2),(s['x'],0)
        a,b=remove(p),remove(q);edges.extend([(p,q),(a,b)])
    elif bypass=='swap_anchors':
        assert record and n==2
        p,q=(stages[0]['rc'],2),(stages[1]['rc'],2)
        a,b=remove(p),remove(q);edges.extend([(p,b),(q,a)])
    elif bypass:raise ValueError(bypass)
    for i,(a,b) in enumerate(edges):
        if i!=cut:u.connect(a,b)
    return u,dict(core=core,source=source,stages=stages,edges=edges)

# explicit ancestry by designated commutation: t first generation, h later
# delta successor, y source successor, a independent carrier.
def audit(n,carrier=False,cut=None,bypass=False,limit=20000,literal=False,record=False):
    start,m=world(n,carrier,cut,bypass,record);ss=m['stages'];memo={};examples={};peak=len(start.agents);visits=0
    target=induced(world(n,carrier,record=record)[0],[m['core']]+([m['source']] if carrier else []))
    def visit(u,events,received,trace):
        nonlocal peak,visits
        key=(tuple(sorted(u.agents.items())),tuple(sorted(u.wires.items())),u.next_id,u.tick,u.fuel,events,received)
        if not literal and key in memo:return memo[key]
        if visits>=limit:return Counter(node_bound=1)
        visits+=1;peak=max(peak,len(u.agents));ev=dict(events);ps=u.active_pairs();error=None
        def b(i,k,off=0):return ev.get((i,k),-100)+off
        def core(i):return m['core'] if i==0 else b(i-1,'h')
        def src(i):return m['source'] if i==0 else b(i-1,'x' if record else 'y',3)
        def absent(*ids):return not set(ids)&u.agents.keys()
        def receipt(i):
            return receipt_shape(u,ss[i]['m'])==b(i,'rc',3)
        def record_ready(i):return receipt(i) and absent(ss[i]['g'],ss[i]['rc'],b(i,'rc'),b(i,'rc',1),b(i,'rc',2),b(i,'x'),b(i,'x',1),b(i,'x',2))
        def finished(i):
            s=ss[i];return loop(u,b(i,'h'),'delta') and absent(core(i),b(i,'t'),b(i,'t',1),b(i,'t',2),b(i,'t',3),s['h'],s['c'],s['d'],s['e'],s['f'],b(i,'h',1),b(i,'h',2),b(i,'h',3))
        for i,s in enumerate(ss):
            for p in ps:
                pp=set(p)
                if s['t'] in pp and not (pp=={s['t'],core(i)} and loop(u,core(i),'delta') and (i==0 or (finished(i-1) and (not carrier or (i-1 in received and loop(u,src(i),'gamma') and (not record or record_ready(i-1))))))):error='input_before_reconstruction'
                if s['h'] in pp and pp!={s['h'],b(i,'t')}:error='second_generation_wrong_parent'
                if carrier:
                    if s['y'] in pp and not (pp=={s['y'],src(i)} and loop(u,src(i),'gamma') and finished(i)):error='source_before_delta_completion'
                    if s['a'] in pp and pp!={s['a'],b(i,'y',2)}:error='adapter_wrong_partner'
                    if s['x'] in pp and not (pp=={s['x'],b(i,'a',3)} and loop(u,b(i,'a',3),'gamma') and finished(i) and (absent(s['b'],b(i,'y',3)) if record else loop(u,b(i,'y',3),'gamma')) and absent(s['j'],b(i,'a'),b(i,'a',1),b(i,'a',2),b(i,'y'),b(i,'y',1),b(i,'y',2))):error='receiver_before_reconstruction'
                    if record and s['rc'] in pp and pp!={s['rc'],b(i,'x',2)}:error='receipt_wrong_partner'
            if record:
                actual=receipt_shape(u,s['m'])
                if actual is not None and actual!=b(i,'rc',3):error='wrong_receipt_ancestry'
                if (i,'rc') in ev and not receipt(i) and absent(b(i,'rc'),b(i,'rc',1)):error='missing_receipt_after_cleanup'
        if error:label='unsafe';out=Counter(unsafe=1)
        elif not ps:
            final=[core(n)]+([src(n)] if carrier else [])
            outside={s['m'] for s in ss}|{b(i,'rc',3) for i in range(n)} if record else set()
            good=set(u.agents)==set(final)|outside and all(a>=start.next_id for a in final) and all((a,0) not in u.wires for a in final) and verify_mapping(target,induced(u,final),dict(zip([m['core']]+([m['source']] if carrier else []),final))) and len(ev)==n*(6 if record else 4 if carrier else 2) and (not carrier or len(received)==n) and finished(n-1) and (not record or all(record_ready(i) for i in range(n)))
            label='strict' if good else 'terminal_reject';out=Counter({label:1})
        elif not u.fuel:label='fuel_bound';out=Counter(fuel_bound=1)
        else:
            label=None;out=Counter()
            for p in ps:
                ee=dict(ev);rr=set(received)
                if {u.agents[a] for a in p}=={'gamma','delta'}:
                    if len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
                    for i,s in enumerate(ss):
                        for k in (('t','h','y','a','x','rc') if record else ('t','h','y','a') if carrier else ('t','h')):
                            if s[k] in p:ee[i,k]=u.next_id
                if carrier:
                    for i,s in enumerate(ss):
                        if s['x'] in p:rr.add(i)
                v=Universe.from_state(u.state());step=native_step(v,p)
                if record:
                    invalid=False
                    for i,s in enumerate(ss):
                        old,new=receipt_shape(u,s['m']),receipt_shape(v,s['m'])
                        if new is not None and new!=old:
                            base=ee.get((i,'rc'),-100)
                            if new!=base+3 or set(p)!={base,base+1}:invalid=True
                        if old is not None and new!=old:invalid=True
                    if invalid:
                        out['unsafe']+=1;examples.setdefault('unsafe',dict(trace=trace+[step],state=v.state(),events=tuple(sorted(ee.items())),received=tuple(sorted(rr)),error='receipt_birth_or_persistence',enabled=v.active_pairs()));continue
                out.update(visit(v,tuple(sorted(ee.items())),tuple(sorted(rr)),trace+[step]))
        if label:examples.setdefault(label,dict(trace=trace,state=u.state(),events=events,received=received,error=error,enabled=ps))
        if not literal:memo[key]=out
        return out
    counts=visit(start,(),(),[])
    return dict(n=n,carrier=carrier,record=record,cut=cut,bypass=bypass,initial=start.state(),metadata=m,counts=dict(counts),states=visits,peak=peak,examples=examples)

if __name__=='__main__':
    for c in (False,True):
        for n in (1,2,4,8,16):
            r=audit(n,c);print(c,n,r['counts'],r['states'],r['peak'],flush=True)
            if 'strict' not in r['counts']:
                print([(k,v['error'],v['enabled'],v['state']) for k,v in r['examples'].items()],flush=True);break
