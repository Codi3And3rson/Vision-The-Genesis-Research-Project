"""G-086 native replay, literal preparation enumeration and controls."""
import json
from collections import Counter
from genesis_kernel import Universe
from g064_recurrence import native_step
from g086_cleanup import ROOT,world,audit,ROLES,KINDS,BIRTH,EVENTS,loop,receipt_shape
from g085_mixed import audit as inherited_audit
from g076_boundary import audit as protected_audit

def preparation_literal(control=None):
    u,m=world(1,control=control);s=m['stages'][0];ids=m['ids'];out=Counter();bad=[]
    def walk(v,ev,path,early):
        ps=v.active_pairs();x=s['x'];hit=next((p for p in ps if x in p),None)
        if hit:
            a=ev.get('h',-100);c=ev.get('clean',-100);k=ev.get('k',-100);t=ev.get('t',-100)
            removed={ids['core'],ids['collector'],*[s[z] for z in ('t','h','c','v','f','k','j')],*[t+i for i in range(4)],*[a+i for i in (1,2,3)],*[c+i for i in (0,1,2)],*[k+i for i in (0,1,2)]}
            good=set(hit)=={x,c+3} and loop(v,a,'delta') and loop(v,k+3,'gamma') and loop(v,c+3,'gamma') and t+3<a and a+3<c and c+3<k and not removed&v.agents.keys()
            out['strict' if good else 'unsafe']+=1
            if good:out['internal_k_before_core_ready' if early else 'internal_k_after_core_ready']+=1
            elif not bad:bad.append(dict(pairs=path,state=v.state(),enabled=hit))
            return
        if not ps:out['terminal_reject']+=1;return
        if not v.fuel:out['fuel_bound']+=1;return
        for p in ps:
            if {v.agents[a] for a in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
            ee=dict(ev);e=early
            if {v.agents[a] for a in p}=={'gamma','delta'}:
                for z in ('t','h','k'):
                    if s[z] in p:ee[z]=v.next_id
                if ids['collector'] in p:ee['clean']=v.next_id
                if s['k'] in p:e=not loop(v,ee.get('h',-100),'delta')
            w=Universe.from_state(v.state());w.rewrite(*p);walk(w,ee,path+[p],e)
    walk(u,{},[],False)
    return dict(counts=dict(out),counterexample=bad)

def replay(a):
    v=Universe.from_state(a['initial']);m=a['metadata'];ss=m['stages'];ids=m['ids'];ev={};received=[];receipts={};births=consumed=0;peak=len(v.agents);initial=peak;clean=[]
    def role(i,r):
        if i==0:return ids[r]
        k,o=BIRTH[r];x=ev.get((i-1,k));return None if x is None else x+o
    for step in a['examples']['strict']['trace']:
        p=tuple(step['pair']);assert p in v.active_pairs();pp=set(p)
        for i,s in enumerate(ss):
            if s['t'] in pp:
                assert pp=={s['t'],role(i,'core')} and all(loop(v,role(i,r),k) for r,k in zip(ROLES,KINDS))
                if i:assert receipt_shape(v,ss[i-1]['m'])==receipts[i-1]
            if role(i,'collector') in pp:
                assert pp=={role(i,'collector'),ev[i,'h']+1};assert loop(v,role(i,'collector'),'gamma');clean.append((i,role(i,'collector'),ev[i,'h']+1,v.next_id))
            if s['x'] in pp:
                assert pp=={s['x'],ev[i,'clean']+3};assert all(loop(v,x,k) for x,k in ((ev[i,'h'],'delta'),(ev[i,'k']+3,'gamma'),(ev[i,'clean']+3,'gamma')))
                assert not {ev[i,'t'],ev[i,'t']+1}&v.agents.keys();received.append((i,'intermediate',v.tick+1))
            if s['rec'] in pp:
                assert pp=={s['rec'],ev[i,'y']+3};assert loop(v,ev[i,'y']+3,'gamma') and loop(v,ev[i,'e']+3,'gamma');received.append((i,'downstream',v.tick+1))
            if s['at'] in pp:assert receipt_shape(v,s['m'])==receipts[i]
            if step['rule']=='gamma-delta':
                for k in EVENTS:
                    if k!='clean' and s[k] in pp:ev[i,k]=v.next_id
                if role(i,'collector') in pp:ev[i,'clean']=v.next_id
        assert native_step(v,p)==step;births+=len(step['born']);consumed+=len(step['consumed']);peak=max(peak,len(v.agents))
        for i,s in enumerate(ss):
            r=receipt_shape(v,s['m'])
            if r is not None and i not in receipts:
                assert r==ev[i,'rc']+3 and pp=={ev[i,'rc'],ev[i,'rc']+1};receipts[i]=r
            if i in receipts:assert r==receipts[i]
    assert v.state()==a['examples']['strict']['state']
    for i in range(a['n']):
        assert ev[i,'t']+3<ev[i,'h'] and ev[i,'h']+3<ev[i,'clean'] and ev[i,'clean']+3<ev[i,'k'];assert not {ev[i,'t'],ev[i,'t']+1}&v.agents.keys()
    assert all(loop(v,role(a['n'],r),k) for r,k in zip(ROLES,KINDS));assert len(clean)==len(receipts)==a['n'] and len(received)==2*a['n']
    return dict(initial=initial,births=births,consumed=consumed,final=len(v.agents),peak_trace=peak,rewrites=v.tick,received=received,receipts=receipts,cleaner_lineage=clean)

def experiment():
    base=[audit(n) for n in (1,2,3,4,8,16)]
    assert all(a['counts']=={'strict':33440**a['n']} for a in base)
    print('baseline',[(a['n'],a['counts'],a['states'],a['peak']) for a in base],flush=True)
    local=preparation_literal();bypass_local=preparation_literal('carrier_bypass');print('literal preparation',local['counts'],bypass_local['counts'],flush=True)
    assert local['counts']['strict']==836 and not local['counts'].get('unsafe') and bypass_local['counts']['unsafe']>0
    controls={k:audit(2,control=k,limit=4000) for k in ('carrier_bypass','release_bypass','continuation_bypass','swap_anchors')}
    cuts=[audit(2,cut=i,limit=4000) for i in range(len(world(2)[1]['edges']))]
    print('controls',[(k,a['counts']) for k,a in controls.items()],flush=True)
    print('cuts',len(cuts),sum((Counter(a['counts']) for a in cuts),Counter()),[(a['cut'],a['counts']) for a in cuts if a['counts'].get('strict')],flush=True)
    old=[]
    for f,b in ((inherited_audit,9600),(protected_audit,400)):
        for n in (1,2,4,8,16):
            a=f(n);assert a['counts']=={'strict':b**n};old.append(dict(base=b,n=n,counts=a['counts'],states=a['states']))
    r=dict(baseline=base,preparation=local,bypass_preparation=bypass_local,controls=controls,cuts=cuts,resources=replay(base[-1]),inherited=old)
    print('resources',{k:v for k,v in r['resources'].items() if k not in ('received','receipts','cleaner_lineage')},flush=True)
    (ROOT/'g086_results.json').write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':experiment()
