"""Finite serial same-type receiver inheritance, with native gated token sources."""
import json
from pathlib import Path
from genesis_kernel import Universe,digest
from g056_selftimed import EDGE_BANK,INITIAL_KINDS

def build(n=3,cut=None,mode='gated'):
    if n<1:raise ValueError(n)
    u=Universe(capacity=40*n+20,fuel=20*n+20);edges=[]
    def agent(k):return u.new_agent(k)
    def wire(a,p,b,q):edges.append(((a,p),(b,q)))
    R=agent('gamma');dock=agent('gamma')
    cleaners=[(agent('delta'),agent('delta')) for _ in range(n+1)]
    stages=[]
    for i in range(n):
        ids={j:agent(k) for j,k in enumerate(INITIAL_KINDS,1) if j!=7}
        c,L,H,M,N,A,B=[agent('gamma') for _ in range(7)]
        stages.append(dict(src=ids,c=c,L=L,H=H,M=M,N=N,A=A,B=B))
    wire(R,1,cleaners[0][0],0);wire(R,2,cleaners[0][1],0)
    for i,st in enumerate(stages):
        ids=st['src'];c,L,H,M,N,A,B=(st[k] for k in ('c','L','H','M','N','A','B'))
        a,b=cleaners[i];na,nb=cleaners[i+1]
        for x,y in EDGE_BANK['D']:
            if x== (1,0) or y==(7,1):continue
            wire(ids[x[0]],x[1],ids[y[0]],y[1])
        if i==0:wire(ids[1],0,ids[2],0);wire(ids[9],2,R,0)
        # Token auxiliaries route to the same local roles in every stage.
        wire(ids[5],2,L,1);wire(ids[6],2,c,0)
        wire(c,1,c,2)
        # p,q delta annihilation forwards successor auxiliaries to next cleaners.
        wire(a,1,na,0);wire(b,1,nb,0)
        wire(a,2,L,0);wire(b,2,H,0)
        # s annihilation closes bridge only once both delta cleanups are done.
        nxt=stages[i+1]['src'] if i+1<n else None
        target=(nxt[9],2) if nxt else (dock,1)
        if mode=='bypass' and i==0:
            # Direct delivery to next source output, and independently start source.
            edges.remove(((ids[5],2),(L,1)));wire(ids[5],2,*target)
        else:wire(H,2,*target)
        wire(L,2,M,0);wire(H,1,N,0)
        wire(M,1,A,1);wire(N,2,B,1)
        if nxt:
            if mode=='bypass' and i==0:wire(nxt[1],0,nxt[2],0)
            else:wire(M,2,nxt[1],0);wire(N,1,nxt[2],0)
    if cut is not None:edges.pop(cut)
    for a,b in edges:u.connect(a,b)
    return u,edges,dict(R=R,dock=dock,cleaners=cleaners,stages=stages)

def audit(n=3,cut=None,mode='gated'):
    u,edges,roles=build(n,cut,mode);initial=u.state();first=u.next_id
    stages=roles['stages'];cl=roles['cleaners'];R=roles['R'];dock=roles['dock'];groups=[]
    def pair(a,b):return tuple(sorted((a,b)))
    for i,st in enumerate(stages):
        ids=st['src'];t=first+8*i;p,q,r,s=range(t+4,t+8);recv=R if i==0 else t-2
        groups.extend([(i,'source',[pair(ids[1],ids[2])]),(i,'source_cleanup',[pair(ids[4],t+1),pair(ids[5],t+2),pair(ids[6],t+3)]),(i,'source_relay',[pair(ids[8],ids[9])]),(i,'receipt',[pair(recv,t)]),(i,'receiver_cleanup',[pair(cl[i][0],p),pair(cl[i][1],q),pair(st['c'],s)]),(i,'gate',[pair(st['L'],st['H'])]),(i,'record',[pair(st['M'],st['N'])])])
    memo={};examples={};nodes=0
    def check(v,g,remaining):
        # Exactly these active pairs must exist; never use the prediction to select a subset.
        if set(v.active_pairs())!=set(remaining):return 'active_set_mismatch'
        completed=n if g==len(groups) else groups[g][0]
        for j in range(completed):
            st=stages[j]
            if v.wires.get((st['A'],1))!=(st['B'],1):return 'missing_persistent_record'
        if g==len(groups):
            r=first+8*(n-1)+6
            if v.agents.get(r)!='gamma' or v.wires.get((r,0))!=(dock,1) or any(v.wires.get((r,k))!=(cl[n][k-1],0) for k in (1,2)):return 'terminal_interface'
            return None
        i,phase,_=groups[g];st=stages[i];t=first+8*i;recv=R if i==0 else t-2;r=t+6
        if phase=='receipt':
            if v.agents.get(t)!='delta' or v.agents.get(recv)!='gamma':return 'wrong_type'
            if [v.wires.get((t,k)) for k in (1,2)]!=[(st['L'],1),(st['c'],0)]:return 'wrong_token_interface'
            if [v.wires.get((recv,k)) for k in (1,2)]!=[(cl[i][0],0),(cl[i][1],0)]:return 'wrong_receiver_interface'
        if phase in ('gate','record'):
            if v.agents.get(r)!='gamma' or [v.wires.get((r,k)) for k in (1,2)]!=[(cl[i+1][0],0),(cl[i+1][1],0)]:return 'wrong_successor_interface'
            if any(a in v.agents for a in (recv,t,t+4,t+5,t+7,*cl[i],st['c'])):return 'cleanup_incomplete'
            target=(st['L'],1) if phase=='gate' else (stages[i+1]['src'][9],2) if i+1<n else (dock,1)
            if v.wires.get((r,0))!=target:return 'wrong_successor_principal'
        return None
    def visit(v,g,remaining,log):
        nonlocal nodes
        key=(digest(v.state()),g,tuple(sorted(remaining)))
        if key in memo:return memo[key]
        nodes+=1
        reason=check(v,g,remaining)
        if reason or g==len(groups) or not v.fuel:
            label=reason or ('success' if g==len(groups) else 'bounded')
            examples.setdefault(label,dict(log=list(log),state=v.state(),phase=g))
            ans=(int(label=='success'),int(label not in ('success','bounded')),int(label=='bounded'))
        else:
            counts=[0,0,0]
            for p in v.active_pairs():
                w=Universe.from_state(v.state());start=w.next_id
                try:rule=w.rewrite(*p)
                except RuntimeError:counts[2]+=1;continue
                nxt=[x for x in remaining if x!=p];ng=g
                if not nxt:
                    ng+=1;nxt=groups[ng][2] if ng<len(groups) else []
                sub=visit(w,ng,nxt,log+({'pair':p,'rule':rule,'born':list(range(start,w.next_id)),'hash':digest(w.state())},))
                for k,x in enumerate(sub):counts[k]+=x
            ans=tuple(counts)
        memo[key]=ans;return ans
    success,rejected,bounded=visit(u,0,groups[0][2],())
    return dict(n=n,cut=cut,mode=mode,initial=initial,roles=roles,nodes=nodes,success=success,rejected_prefixes=rejected,bounded=bounded,examples=examples)

def bypass_witness():
    # Both the first data gate and the record-controlled source trigger are bypassed.
    # An adversarial scheduler advances sources, then the receipts, delaying receiver cleanup.
    u,edges,roles=build(2,mode='bypass');initial=u.state();first=u.next_id;log=[]
    st0,st1=roles['stages'];sources=[set(st['src'].values()) for st in (st0,st1)]
    # Finish source 1 then receipt 1, leaving its three cleanup pairs untouched.
    def step(p):
        start=u.next_id;rule=u.rewrite(*p);log.append(dict(pair=p,rule=rule,born=list(range(start,u.next_id)),hash=digest(u.state())))
    for i in range(2):
        for _ in range(5):
            p=next(p for p in u.active_pairs() if set(p)&sources[i]);step(p)
        if i==0:step(tuple(sorted((roles['R'],first))))
    r=first+6;t=first+8;pair2=tuple(sorted((r,t)))
    assert pair2 in u.active_pairs()
    assert all(x in u.agents for x in (*roles['cleaners'][0],st0['c'],st0['L'],st0['H']))
    before=u.state();step(pair2)
    return dict(initial=initial,log=log,before_premature_receipt=before,terminal_prefix=u.state(),pair=pair2,prior_cleanup_still_present=True)

def experiment():
    return dict(objective='G-063',baselines=[audit(n) for n in (1,2,3,4,8)],cuts=[audit(2,cut=i) for i in range(len(build(2)[1]))],bypass=bypass_witness())
if __name__=='__main__':
    d=experiment();Path('g063_results.json').write_text(json.dumps(d,indent=2)+'\n')
    for r in d['baselines']:print(r['n'],len(r['initial']['agents']),len(r['initial']['wires']),r['nodes'],r['success'],r['rejected_prefixes'],r['bounded'])
    print('cuts',len(d['cuts']),{k:sum(r[k] for r in d['cuts']) for k in ('nodes','success','rejected_prefixes','bounded')})
    print('bypass premature pair',d['bypass']['pair'])
