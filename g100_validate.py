"""Independent literal path checks, topology reproduction and native certificate replay."""
from g100_follow import *
from g100_delayed import delayed_candidates
from g098_validation import audit_phase

def read(f):return json.loads(Path(f).read_text())
def equal(a,b):return json.loads(json.dumps(a))==b

def validate_layouts():
    c=Counter();keys=set()
    for f in sorted(Path('.').glob('g100_linked_*.json'))+[Path('g100_delayed.json')]:
        d=read(f);delayed=f.name=='g100_delayed.json';gen=delayed_candidates() if delayed else candidates(d['n'],d['attempts']);counts=Counter();paths=Counter();visits=0
        for u,r in zip(gen,d['rows'],strict=True):
            assert equal(u.state(),r['initial']);k=canon(u);assert k not in keys;keys.add(k)
            a=(audit_delayed if delayed else audit)(u);assert a['status']==r['status']
            if r['audit'] is not None:assert equal(a,r['audit'])
            counts[a['status']]+=1;paths.update(a.get('counts',{}));visits+=a['visits'];c['layouts']+=1
        assert counts==d['counts'] and paths==d['paths'] and visits==d['visits'];c['visits']+=visits;c['protected_paths']+=paths['protected']
        print(f.name, len(d['rows']),flush=True)
    return dict(c)

def literal_four(u,mode):
    """Independent full traversal, not the early-rejection prefix observer."""
    ends=set();orders=0;peak=len(u.agents)
    def walk(v,rules,states):
        nonlocal orders,peak
        peak=max(peak,len(v.agents))
        if len(rules)==4:
            assert Counter(rules)=={'gamma-delta':2,'gamma-gamma':1,'delta-delta':1}
            assert len(v.active_pairs())==len(mixed(v))==1
            if mode=='direct':
                assert all(not m for i,m in enumerate(states[1:],1) if rules[:i].count('gamma-delta')==2)
            else:
                assert rules[0]==rules[-1]=='gamma-delta' and not states[1] and not states[2] and len(states[3])==1
            ends.add(canon(v));orders+=1;return
        assert v.active_pairs()
        for p in v.active_pairs():
            x=fork(v);r=x.rewrite(*p);walk(x,rules+[r],states+[mixed(v)])
    walk(u,[],[]);assert len(ends)==1 and canon(u) not in ends
    return orders,peak,next(iter(ends))

def validate_follow():
    d=read('g100_follow.json');c=Counter();rng=random.Random(100100)
    for r in d['rows']:
        u=Universe.from_state(r['initial']);assert len(r['bursts'])==1
        mode=r['modes'][0];orders,peak,end=literal_four(u,mode);assert orders==(6 if mode=='direct' else 2);c['literal_orders']+=orders;c['literal_cases']+=1
        for p in r['bursts'][0]:u.rewrite(*p);c['boundary_rewrites']+=1
        assert equal(u.state(),r['terminal']) and canon(u)==end
        a,mode2=audit_any(u);assert a['status']==r['next_local'] and r['outcome']=='local_contract_lost'
        assert a['status'] not in ('strict_handoff','strict_return')
        s=u.state();cl=r['classification']
        for phase in cl['phases']:s=audit_phase(s,phase,c,rng)
        assert cl['status']==cl['phases'][-1]['status'] and s==cl['terminal'];c['classifications']+=1
    return dict(c)

if __name__=='__main__':
    which=sys.argv[1];a={'layouts':validate_layouts,'follow':validate_follow}[which]();Path(f'g100_validation_{which}.json').write_text(json.dumps(a,indent=2));print(a,flush=True)
