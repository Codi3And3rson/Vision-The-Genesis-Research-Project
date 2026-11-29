"""Reproducible experiments and independent schedule-poset check."""
from collections import Counter
from itertools import permutations
import json
from g084_later import ROOT,world,audit,loop,receipt_shape
from g076_boundary import audit as baseline_audit
from genesis_kernel import Universe
from g064_recurrence import native_step

VARIANTS={'direct':(False,False),'carrier':(True,False),'receipt':(True,True)}

def poset():
    # h second commutation; c first delta consumption; k first gamma cleanup;
    # d second delta cleaner; e/f two gamma splices.
    counts=Counter()
    for p in permutations('hckdef'):
        if p.index('h')<p.index('d') and all(p.index(x)<min(p.index('e'),p.index('f')) for x in 'hck'):
            counts['all']+=1
            counts['closure_and_handoff_same_last_step' if p[-1] in 'ef' else 'delta_cleanup_last']+=1
    return dict(counts)

def replay(r):
    """Independent ancestry/resource observation of one stored strict trace."""
    u=Universe.from_state(r['initial']);m=r['metadata'];ss=m['stages'];e=r['examples']['strict'];ev={};received=set();receipts={};coupled=[];ready_delta={};source_enabled={};max_agents=len(u.agents)
    for step in e['trace']:
        p=tuple(step['pair']);assert p in u.active_pairs();before=set(u.agents);pre={i:receipt_shape(u,s['m']) for i,s in enumerate(ss)} if r['record'] else {}
        for i,s in enumerate(ss):
            if step['rule']=='gamma-delta':
                for k in ('t','h','y','a','x','rc'):
                    if s.get(k) in p:ev[i,k]=u.next_id
            if s.get('x') in p:received.add(i)
            if s['t'] in p and i:
                assert loop(u,ev[i-1,'h'],'delta') and not {ev[i-1,'t'],ev[i-1,'t']+1}&before
                if r['carrier']:assert i-1 in received
                if r['record']:assert receipt_shape(u,ss[i-1]['m'])==ev[i-1,'rc']+3
        assert native_step(u,p)==step
        max_agents=max(max_agents,len(u.agents))
        for i,s in enumerate(ss):
            if (i,'h') in ev and i not in ready_delta and loop(u,ev[i,'h'],'delta'):
                ready_delta[i]=u.tick
            if r['carrier'] and i not in source_enabled and any(s['y'] in p for p in u.active_pairs()):
                source_enabled[i]=u.tick
                assert i in ready_delta and not {ev[i,'t'],ev[i,'t']+1}&u.agents.keys()
            if r['record']:
                new=receipt_shape(u,s['m'])
                if new is not None and new!=pre[i]:
                    assert i not in receipts and new==ev[i,'rc']+3 and set(p)=={ev[i,'rc'],ev[i,'rc']+1};receipts[i]=new
                if i in receipts:assert new==receipts[i]
    assert u.state()==e['state'];assert len(ready_delta)==r['n']
    assert all(ev[i,'h']>ev[i,'t']+3 for i in range(r['n']))
    assert all(not {ev[i,'t'],ev[i,'t']+1}&u.agents.keys() for i in range(r['n']))
    return dict(initial_agents=len(r['initial']['agents']),final_agents=len(u.agents),births=sum(len(s['born']) for s in e['trace']),consumed=sum(len(s['consumed']) for s in e['trace']),rewrites=len(e['trace']),trace_peak=max_agents,delta_ready_ticks=ready_delta,source_enabled_ticks=source_enabled,received=sorted(received),receipts=receipts)

def experiment():
    rows={};cuts={};controls={};resources={}
    for name,(c,r) in VARIANTS.items():
        rows[name]=[audit(n,c,record=r) for n in (1,2,3,4,8,16)]
        assert all(a['counts']=={'strict':{'direct':48,'carrier':240,'receipt':6000}[name]**a['n']} for a in rows[name])
        resources[name]=replay(rows[name][-1])
        cuts[name]=[audit(2,c,record=r,cut=i,limit=2000) for i in range(len(world(2,c,record=r)[1]['edges']))]
        controls[name]=audit(2,c,record=r,bypass=True,limit=2000)
        print(name,rows[name][-1]['counts'],rows[name][-1]['states'],resources[name],flush=True)
    for name,c,r in [('source',True,False),('release',True,False),('swap_anchors',True,True)]:controls[name]=audit(2,c,record=r,bypass=name,limit=2000)
    baseline=[]
    for n in (1,2,4,8,16):
        a=baseline_audit(n);assert a['counts']=={'strict':400**n};baseline.append(dict(n=n,counts=a['counts'],states=a['states']))
    data=dict(variants=rows,cuts=cuts,controls=controls,resources=resources,poset=poset(),baseline=baseline)
    (ROOT/'g084_results.json').write_text(json.dumps(data,indent=2)+'\n')
    return data
if __name__=='__main__':experiment()
