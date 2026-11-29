"""Type-sensitive retention with one passive junction, not active reacquisition.
Same initial indexed wiring in open and closed cases, only tag symbol differs.
"""
from g090_selection import *

def audit_retention(payload,tag='gamma',literal=False,trace=False,limit=50000):
    assert payload!=F and tag in ('gamma','delta')
    t=D(G(payload),F) if tag=='gamma' else D(D(payload,F),F)
    u,labs,res=build(t);obs=observer(t,u,res);model,leaves,roots,used,hidden,*_=obs
    # Initial generic storage junction. Tag aux2 and the sibling branch both
    # terminate at different auxiliary ports of the same dormant delta agent.
    anchor=u.new_agent('delta');labs[anchor]=('junction','')
    u.connect((res['1'],2),(anchor,1));u.connect((res[''],2),(anchor,2));u.validate()
    docks={'2':(anchor,2)}
    if tag=='delta':docks['12']=(anchor,1)
    root=res['11'];initial=u.state();memo={};states=0;peak=len(u.agents);example=None
    def protected(v,terminal=False):
        _,_,_,_,hid,internal,syms,rootids=obs
        if not all(v.agents.get(a)==s for a,s in syms.items()):return False
        if v.agents.get(anchor)!='delta' or (anchor,0) in v.wires:return False
        for a in hid:
            for p in range(1 if v.agents[a]=='epsilon' else 3):
                x=(a,p);y=v.wires.get(x)
                if x in internal:
                    if y!=internal[x]:return False
                elif a in rootids and p==0:
                    if terminal:
                        if y!=((anchor,1) if tag=='gamma' and a==root else None):return False
                    elif y is not None and (y[1]==0 or y[0] in hid):return False
                    elif tag=='gamma' and a==root and y is None:return False
                elif y is not None:return False
        return True
    def final(v,l):
        if not protected(v,True) or v.tick!=len(model):return False
        seen=set()
        for a,s in v.agents.items():
            if a in hidden or a==anchor:continue
            typ,p=l[a]
            if typ not in ('seed','carrier') or p not in leaves or p in seen or s!='gamma' or v.wires.get((a,1))!=(a,2) or v.wires.get((a,0))!=docks.get(p):return False
            seen.add(p)
        return seen==leaves
    def visit(v,l,hist):
        nonlocal states,peak,example
        k=key(v,l)
        if not literal and k in memo:return memo[k]
        if states>=limit:return (0,0,1)
        states+=1;peak=max(peak,len(v.agents));out=[0,0,0]
        if not protected(v):out[1]=1
        else:
            ps=v.active_pairs();event_check(model,l,ps)
            if not ps:
                ok=final(v,l);out[0 if ok else 1]=1
                if ok and example is None:example=hist
            else:
                for q in ps:
                    try:w,m=advance(v,l,q,used)
                    except RuntimeError:out[2]+=1;continue
                    for i,n in enumerate(visit(w,m,hist+[q])):out[i]+=n
        if not literal:memo[k]=tuple(out)
        return tuple(out)
    good,bad,bounded=visit(u,labs,[])
    ret=dict(payload=payload,tag=tag,orders=good,rejected=bad,bounded=bounded,states=states,peak=peak,initial_agents=len(u.agents),protected_agents=len(hidden),survivors=len(leaves),rewrites=len(model),connected_retention=tag=='gamma' and good>0 and not bad and not bounded)
    if trace and example is not None:
        v=Universe.from_state(initial);log=[]
        for p in example:log.append(native_step(v,p))
        ret.update(initial=initial,trace=log,terminal=v.state(),anchor=anchor,protected_ids=sorted(hidden),payload_root=root)
    return ret
