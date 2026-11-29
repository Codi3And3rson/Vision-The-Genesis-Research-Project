"""Cross-boundary economy screen, native replay, controls and regression."""
import json
from collections import Counter
from itertools import product
from g085_mixed import ROOT,world,audit,ROLES,KINDS,BIRTH,EVENTS,loop,receipt_shape
from genesis_kernel import Universe
from g064_recurrence import native_step,matchings
from g076_boundary import audit as old_audit

def candidates():
    u,m=world(1);s=m['stages'][0]
    for k,l in product(('c','d','v','f'),('j','z','w','g','b')):
        gone=(s[k],s[l]);ps=[]
        for a,b in m['edges']:
            if a[0] in gone and b[0] not in gone:ps.append(b)
            if b[0] in gone and a[0] not in gone:ps.append(a)
        for joins in matchings(sorted(ps),True):yield (k,l),(gone,joins)

def screen():
    rows=[]
    for names,mut in candidates():
        a=audit(1,mutation=mut,limit=1200,trace=False)
        rows.append(dict(deleted=names,mutation=mut,counts=a['counts'],states=a['states']))
    return rows

def replay(a):
    u=Universe.from_state(a['initial']);ex=a['examples']['strict'];ss=a['metadata']['stages'];events={};received=[];receipts={};peak=len(u.agents);start=len(u.agents);births=consumed=0
    for step in ex['trace']:
        p=tuple(step['pair']);assert p in u.active_pairs()
        for i,s in enumerate(ss):
            if step['rule']=='gamma-delta':
                for k in EVENTS:
                    if s[k] in p:events[i,k]=u.next_id
            if s['x'] in p:
                assert loop(u,events[i,'h'],'delta') and loop(u,events[i,'a']+3,'gamma') and loop(u,events[i,'k']+2,'gamma');received.append((i,'intermediate',u.tick+1))
            if s['rec'] in p:
                assert loop(u,events[i,'y']+3,'gamma') and loop(u,events[i,'e']+3,'gamma');received.append((i,'downstream',u.tick+1))
            if s['t'] in p and i:
                assert not {events[i-1,'t'],events[i-1,'t']+1}&u.agents.keys()
                for r,k in zip(ROLES,KINDS):
                    e,j=BIRTH[r];assert loop(u,events[i-1,e]+j,k)
                assert receipt_shape(u,ss[i-1]['m'])==events[i-1,'rc']+3
        assert native_step(u,p)==step
        births+=len(step['born']);consumed+=len(step['consumed']);peak=max(peak,len(u.agents))
        for i,s in enumerate(ss):
            r=receipt_shape(u,s['m'])
            if r and i not in receipts:
                assert r==events[i,'rc']+3 and set(p)=={events[i,'rc'],events[i,'rc']+1};receipts[i]=r
            if i in receipts:assert r==receipts[i]
    assert u.state()==ex['state'];assert len(received)==2*a['n'] and len(receipts)==a['n']
    for i in range(a['n']):assert events[i,'h']>events[i,'t']+3 and not {events[i,'t'],events[i,'t']+1}&u.agents.keys()
    return dict(initial=start,births=births,consumed=consumed,final=len(u.agents),peak_trace=peak,rewrites=u.tick,received=received,receipts=receipts)

def experiment():
    base=[audit(n) for n in (1,2,3,4,8,16)]
    assert all(a['counts']=={'strict':9600**a['n']} for a in base)
    print('baseline',[(a['n'],a['counts'],a['states']) for a in base],flush=True)
    controls={k:audit(2,control=k,limit=4000) for k in ('collector_bypass','carrier_bypass','release_bypass','continuation_bypass','swap_anchors')}
    print('controls',[(k,a['counts']) for k,a in controls.items()],flush=True)
    cuts=[audit(2,cut=i,limit=4000) for i in range(len(world(2)[1]['edges']))]
    print('cuts',len(cuts),sum((Counter(a['counts']) for a in cuts),Counter()),[(a['cut'],a['counts']) for a in cuts if a['counts'].get('strict')],flush=True)
    rows=screen();print('screen',len(rows),sum(a['states'] for a in rows),sum((Counter(a['counts']) for a in rows),Counter()),flush=True)
    print('screen positive',sum(bool(a['counts'].get('strict')) for a in rows),'inconclusive',sum(not any(a['counts'].get(k) for k in ('unsafe','terminal_reject')) and any('bound' in k for k in a['counts']) for a in rows),flush=True)
    old=[]
    for n in (1,2,4,8,16):
        a=old_audit(n);assert a['counts']=={'strict':400**n};old.append(dict(n=n,counts=a['counts'],states=a['states']))
    r=dict(baseline=base,controls=controls,cuts=cuts,screen=rows,resources=replay(base[-1]),inherited=old)
    (ROOT/'g085_results.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
if __name__=='__main__':experiment()
