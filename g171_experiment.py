from g171_symbolic import *
def audit():
    stats=collections.Counter();rows=[]
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);q=tuple(r['q']);h,_=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];full=[]
        while todo:
            m=todo.pop();c=h.counts(m)
            if c==q:full.append(m)
            for i,e in enumerate(h.events):
                if m>>i&1 or c[e['rule']]>=q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
        assert len(seen)==r['ideals'];stats['ideals']+=len(seen)
        if not full:continue
        P,_,_=h.replay(R,full[0]);C=Constraints(R,P,o.defect(full[0]));assert C.q==q
        for m in seen:
            u,_,_=h.replay(R,m);sig=signatures(u);sig.update({('rule',i):v for i,v in enumerate(h.counts(m))});assert C.counts(m)==sig;stats['signature_matches']+=1
        targets={};controls=[]
        for f in sorted(full):
            u,_,_=h.replay(R,f);k=o.defect(f);key=(k,canon(u));targets.setdefault(key,f)
        for (k,top),f in list(targets.items())[:3]:
            P,_,_=h.replay(R,f);C=Constraints(R,P,k)
            for m in seen:
                if m&f!=m:continue
                p=C.propagate(m,C.all^f,collections.Counter());assert p is not None and p[0]&~f==0 and p[1]&f==0;stats['prefix_checks']+=1
            z=C.solve(R,P,k,10000);assert z['witness'];v,c,kk=ledger_trace(R,z['witness']['trace']);assert c==q and kk==k and canon(v)==top
            controls.append(dict(K=k,mask=f,nodes=z['stats']['nodes']));stats['positive_controls']+=1
        rows.append(dict(label=r['label'],ideals=len(seen),full=len(full),targets=len(targets),controls=controls))
    states,tr=phase_states();pos=[]
    for i in (9,21,26,41,42):
        R=clone(states[i]);P,q,k=ledger_trace(R,tr[i:i+4]);z=solve(R,P,k,10000);assert z['witness'];v,c,kk=ledger_trace(R,z['witness']['trace']);assert c==q and kk==k and canon(v)==canon(P);pos.append(dict(window=i,result=z))
    return dict(stats=dict(stats),rows=rows,recurrence=pos)
def run(cap=2000):
    old=load('g168_repair.json')['rows'];alt=load('g170_alternatives.json')['rows'];roots={r['label']:clone(r['root']) for r in old};out=dict(original=[],alternatives=[],integrated=[])
    def add(kind,R,P,K,**meta):
        q=quota(R,P,K)
        z=solve(R,P,K,cap) if min(q)>=0 else dict(K=K,q=q,complete=True,witness=None,stats={'invalid_quota':1})
        z.update(meta);out[kind].append(z);print(kind,{k:v for k,v in meta.items() if k!='daughter'},K,z['complete'],z['stats'],flush=True)
        save('g171_results.json',out)
    for r in old:
        for k in (3,4):add('original',clone(r['remainder']),roots[r['label']],k,label=r['label'])
    for r in alt:
        P=roots[r['label']]
        for i,a in enumerate(r['alternatives']):
            for repair in a['repairs']:
                if repair['status']=='capped':add('alternatives',clone(a['remainder']),P,repair['K'],label=r['label'],alternative=i,split_length=len(a['trace']))
    for r in alt:
        P=roots[r['label']];a=min(r['alternatives'],key=lambda a:len(a['trace']))
        for phase,D in [('early',clone(a['daughter'])),('certified',clone(a['daughter_final']))]:
            T,_=product(P,D)
            for k in range(5):add('integrated',P,T,k,label=r['label'],phase=phase,daughter_size=len(D.agents),daughter=D.state())
    return out
if __name__=='__main__':
    import sys
    if 'audit' in sys.argv:
        z=audit();save('g171_audit.json',z);print(z['stats'],len(z['recurrence']),flush=True)
    else:run()
