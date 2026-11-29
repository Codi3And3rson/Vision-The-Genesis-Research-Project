"""Reproduce topology generation, local proofs, and saved reduction witnesses."""
from g099_prefix import *
from g099_exhaustive import templates
from g098_validation import audit_phase,audit_refined,literal

def equal(a,b):return json.loads(json.dumps(a))==b

def verify_layouts():
    c=Counter();keys=set();dups=0
    for mode,ns in [('cleanup',(4,6,8,10)),('dual',(6,8,10))]:
        for n in ns:
            d=load(f'g099_{mode}_{n}.json');actual=[]
            gen=candidates(n,d['attempts']) if mode=='cleanup' else initial_dual(n,d['attempts'])
            for u,*m in gen:
                if mode=='dual':
                    v=fork(u);assert v.active_pairs()==[(1,2)];v.rewrite(1,2)
                    if v.active_pairs()!=[(3,4)]:continue
                    v.rewrite(3,4);assert (5,6) in mixed(v);l=None
                else:l=local(u,*m)
                actual.append((u.state(),m,l));c['layout_records']+=1
                k=canon(u);dups+=k in keys;keys.add(k)
            assert len(actual)==len(d['rows'])
            for (s,m,l),r in zip(actual,d['rows']):assert equal((s,m,l),[r['initial'],r['meta'],r['local']])
    for n in (4,6,8,10):
        d=load(f'g099_burst_{n}.json');gen=burst_candidates(n,d['attempts']);nrows=0
        for u,r in zip(gen,d['rows'],strict=True):
            assert equal(u.state(),r['initial']) and equal(burst(u),r['local']);nrows+=1;c['layout_records']+=1
            k=canon(u);dups+=k in keys;keys.add(k)
        assert nrows==len(d['rows'])
    d=load('g099_exhaustive.json');nrows=0
    for (u,j),r in zip(templates(),d['rows'],strict=True):
        b=burst(u);assert equal(u.state(),r['initial']) and j==r['template'] and b['status']==r['status']
        if 'local'in r:assert equal(b,r['local'])
        nrows+=1;c['layout_records']+=1;k=canon(u);dups+=k in keys;keys.add(k)
    assert nrows==len(d['rows']);c['distinct']=len(keys);c['duplicates']=dups;return dict(c)

def verify_witnesses():
    c=Counter();rng=random.Random(99901);finite=[];full=[]
    for mode,ns in [('cleanup',(4,6,8,10)),('dual',(6,8,10))]:
        for n in ns:full.extend(load(f'g099_{mode}_{n}.json')['rows'])
    strict=load('g099_exhaustive.json')['strict']
    for r in strict:full.append(dict(initial=r['initial'],**r['classification']))
    for r in full:
        s=r['initial'];prev=None
        for a in r['phases']:
            if prev:assert a['color']==other(prev)
            if a['status'] in ('barrier','normal_form') and len(a['prefix'])<=6:finite.append((s,a['color']))
            s=audit_phase(s,a,c,rng);prev=a['color']
        assert r['status']==a['status'];c['classifications']+=1
    for f in ('g099_refined.json','g099_refined_dual.json'):audit_refined(load(f),c)
    rng.shuffle(finite)
    for s,col in finite[:60]:
        z=literal(s,col);c.update({'literal_'+k:v for k,v in z.items()})
    c['literal_cases']=60;return dict(c)

def verify_prefix():
    d=load('g099_prefix.json');rs=load('g099_exhaustive.json')['strict'];c=Counter()
    for i,r in enumerate(rs):
        a=audit_prefix(r['initial']);assert equal(dict(index=i,**a),d['rows'][i]);c['prefix_records']+=1;c['prefix_visits']+=a['visits'];c['all_protected']+=a['all_protected'];c.update(a['counts'])
    return dict(c)
if __name__=='__main__':
    import sys
    which=sys.argv[1];a={'layouts':verify_layouts,'witnesses':verify_witnesses,'prefix':verify_prefix}[which]();save(f'g099_validation_{which}.json',a);print(a,flush=True)
