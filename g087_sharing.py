"""G087: native ancestry audit and two-helper reduction screen."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
from genesis_kernel import Universe
from g064_recurrence import matchings
from g084_later import loop,receipt_shape
from g086_cleanup import world,audit as old_audit
ROOT=Path(__file__).parent
BASE,M=world(1);S=M['stages'][0];DOCKS=tuple(BASE.new_agent('delta') for _ in range(4));NEXT=BASE.new_agent('gamma')
for k,d in zip(('k','rec','e','at'),DOCKS):BASE.connect((S[k],2),(d,1))
BASE.connect((S['b'],2),(NEXT,0));BASE.capacity=48;BASE.fuel=36
T,X,R,A=(S[k] for k in ('t','x','rec','m'));FIX={1,2,3,4,5,T,X,R,A,*DOCKS,NEXT};HELP=tuple(a for a in S.values() if a not in FIX)
def norm(es):return tuple(sorted(tuple(sorted(tuple(p) for p in e)) for e in es))
EDGES=norm((a,b) for a,b in BASE.wires.items() if a<b)
def build(k,es):
    u=Universe(capacity=48,fuel=36,agents=dict(k),next_id=BASE.next_id)
    for a,b in es:u.connect(a,b)
    u.validate();return u

def audit(u,limit=2000,stop=False,literal=False,cooperative=False):
    floor=u.next_id;memo={};states=0;examples={};why=Counter();best=0
    def visit(v,anc,first,inter,down,core,receipt,path):
        nonlocal states,best
        key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,tuple(sorted(anc.items())),first,inter,down,core,receipt)
        if not literal and key in memo:return memo[key]
        if states>=limit:return Counter(node_bound=1)
        states+=1;ps=v.active_pairs();errors=[]
        def born(a,k,mask):return a is not None and a>=floor and loop(v,a,k) and bool(anc.get(a,0)&mask)
        def dock(d,mask):
            p=v.wires.get((d,1));return p[0] if p and p[1]==0 and born(p[0],'gamma',mask) else None
        roles=[dock(d,1<<i) for i,d in enumerate(DOCKS,1)];r=receipt_shape(v,A)
        if r is not None:
            if not down or not born(r,'gamma',32):errors.append('receipt_wrong_lineage')
            if receipt is None:receipt=r
        if receipt is not None and r!=receipt:errors.append('receipt_lost')
        if core is not None and not born(core,'delta',1):errors.append('core_lost')
        if inter and roles[0] is None:errors.append('collector_lost')
        if not v.tick and ps!=[(1,T)]:errors.append('not_dormant_input')
        for p in ps:
            pp=set(p)
            if 1 in pp and (pp!={1,T} or not loop(v,1,'delta')):errors.append('core_input')
            if 2 in pp and (not first or 1 in v.agents or not loop(v,2,'gamma') or v.agents[next(a for a in p if a!=2)]!='delta'):errors.append('collector_input')
            if X in pp:
                a=next(a for a in p if a!=X);cs=[b for b in v.agents if born(b,'delta',1) and first and b not in first and not set(first)&v.agents.keys()]
                if inter or not born(a,'gamma',2) or roles[0] is None or a in roles or len(cs)!=1 or {1,2}&v.agents.keys():errors.append('intermediate_before_ready')
                else:core=cs[0]
            if 3 in pp and (not inter or not loop(v,3,'gamma') or v.agents[next(a for a in p if a!=3)]!='delta'):errors.append('source_before_intermediate')
            if 4 in pp and (not inter or 3 in v.agents or not loop(v,4,'gamma') or (not cooperative and not any(born(a,'gamma',4) and a not in roles for a in v.agents))):errors.append('release_before_source')
            if R in pp:
                a=next(a for a in p if a!=R)
                if down or not inter or not born(a,'gamma',4) or a in roles or roles[2] is None or {3,4}&v.agents.keys():errors.append('downstream_before_ready')
            if 5 in pp and (not loop(v,5,'gamma') or (not inter if cooperative else (not down or receipt is None or not all(roles[:3])))):errors.append('authorization_before_receipt')
            if pp&{A,*DOCKS}:errors.append('passive_fixture_active')
        hit=next((p for p in ps if NEXT in p),None)
        if hit:
            final={core,*roles,receipt};fixtures={A,*DOCKS,NEXT}
            if not(core in hit and None not in final and len(final)==6 and inter and down and set(v.agents)==final|fixtures and ps==[hit] and all(all((a,i) not in v.wires for i in (0,2)) for a in fixtures-{NEXT}) and all((NEXT,i) not in v.wires for i in (1,2))):errors.append('continuation_before_boundary')
        if not errors:best=max(best,5 if hit else 4 if receipt else 3 if down else 2 if inter else 1 if roles[0] else 0)
        if errors:label='unsafe';why.update(set(errors));out=Counter(unsafe=1)
        elif hit:label='strict';out=Counter(strict=1)
        elif not ps:label='terminal_reject';out=Counter(terminal_reject=1)
        elif not v.fuel:label='fuel_bound';out=Counter(fuel_bound=1)
        else:
            label=None;out=Counter()
            for p in ps:
                mixed={v.agents[a] for a in p}=={'gamma','delta'}
                if mixed and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=Universe.from_state(v.state());aa=dict(anc);mask=0
                for a in p:mask|=aa.pop(a,0)
                if R in p:mask|=32
                ff=(v.next_id,v.next_id+1) if 1 in p and mixed else first
                w.rewrite(*p)
                for a in set(w.agents)-set(v.agents):aa[a]=mask
                out.update(visit(w,aa,ff,inter or X in p,down or R in p,core,receipt,path+[p]))
                if stop and (out['unsafe'] or out['terminal_reject']):break
        if label:examples.setdefault(label,dict(pairs=path,state=v.state(),errors=errors,roles=roles,core=core,receipt=receipt,first=first))
        if not literal:memo[key]=out
        return out
    c=visit(u,{i:1<<(i-1) for i in range(1,6)},(),False,False,None,None,[])
    return dict(counts=dict(c),states=states,reasons=dict(why),best=best,examples=examples,initial=u.state())

def connected(k,es):
    seen={1}
    while True:
        old=len(seen)
        for a,b in es:
            if a[0] in seen or b[0] in seen:seen.update((a[0],b[0]))
        if len(seen)==old:return seen==set(k)

def candidates():
    seen=set()
    for dead in combinations(HELP,2):
        k={a:t for a,t in BASE.agents.items() if a not in dead}
        ports=sorted(a for e in EDGES for a,b in (e,e[::-1]) if a[0] not in dead and b[0] in dead)
        kept=[e for e in EDGES if all(a[0] not in dead for a in e)]
        for joins in matchings(ports,False):
            es=norm(kept+list(joins))
            if not connected(k,es):continue
            for flip in [None]+[a for a in HELP if a in k]:
                kk=dict(k)
                if flip:kk[flip]='gamma' if kk[flip]=='delta' else 'delta'
                key=(tuple(sorted(kk.items())),es)
                if key not in seen:seen.add(key);yield kk,es,dead,flip

def run():
    cal=audit(BASE);print('calibration',cal['counts'],cal['states'],cal['reasons'],flush=True);assert cal['counts']=={'strict':33440}
    rows=[];tot=Counter();best=None;success=[]
    for k,e,d,f in candidates():
        a=audit(build(k,e),limit=400,stop=True);c=a['counts'];status='rejected' if c.get('unsafe') or c.get('terminal_reject') else 'inconclusive' if any('bound' in x for x in c) else 'strict'
        row=dict(deleted=d,flip=f,kinds=k,edges=e,status=status,counts=c,states=a['states'],best=a['best'],reasons=a['reasons']);rows.append(row);tot[status]+=1;tot['states']+=a['states']
        if best is None or (row['best'],row['states'])>(best['row']['best'],best['row']['states']):best=dict(row=row,audit=a)
        if status=='strict':success.append(dict(row=row,audit=a));print('SUCCESS',row,flush=True)
        if len(rows)%2000==0:print(len(rows),tot,flush=True)
    print('final',len(rows),tot,'best',best['row']['best'],flush=True)
    r=dict(calibration=cal,summary=dict(tot),rows=rows,best=best,success=success,progress=dict(Counter(r['best'] for r in rows)))
    (ROOT/'g087_results.json').write_text(json.dumps(r,separators=(',',':'))+'\n');return r
if __name__=='__main__':run()
