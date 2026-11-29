"""Independent native witness replay, no inverse search on replay path."""
from g107_search import *
from g064_recurrence import mapping,verify_mapping
from g106_verify import complete
from g107_frozen import ann_normal,frozen,project

def transfer_path(src,dst,pairs):
    m=mapping(src,dst);assert m and verify_mapping(src,dst,m)
    for p in pairs:
        p=tuple(p);q=tuple(sorted(m[a] for a in p));a,b=src.next_id,dst.next_id
        assert src.rewrite(*p)==dst.rewrite(*q)
        for x in p:del m[x]
        for i in range(src.next_id-a):m[a+i]=b+i
        assert verify_mapping(src,dst,m)
    return m

def replay():
    data=read('g107_inverse.json');targets=read('g107_target_results.json')['rows'];lookup={canon(clone(r['initial'])):r for r in targets};c=Counter();classes={};hist=Counter()
    def check_result(u,r,m=None):
        assert canon(u)==canon(clone(r['terminal']))
        if r['status']=='terminal':assert not u.active_pairs()
        else:
            assert r['status']=='flow_growth';cy=r['cycle']
            if m is not None:cy=[((m[x[0]],x[1]),(m[y[0]],y[1])) for x,y in cy]
            cy=[(tuple(x),tuple(y)) for x,y in cy];cycle_check(u,cy);N=len(u.agents);L=len(cy);hist[L]+=1
            for _ in range(8):cy,_=cycle_step(u,cy);c['growth_rewrites']+=1
            assert len(u.agents)==N+16
    def standalone(r):
        u=clone(r['initial']);key=canon(u);v=clone(u)
        if key in classes:assert classes[key]==r['status'];c['duplicate']+=1
        classes[key]=r['status'];c['records']+=1
        for p in r['prefix']:v.rewrite(*p);c['classification_rewrites']+=1
        check_result(v,r);c[r['status']]+=1
    for r in targets:standalone(r)
    for r in data['rows']:
        u=clone(r['initial']);key=canon(u);v=clone(u);t=clone(r['target']);assert not mixed_pairs(u)
        z=predict(u,r['pairs'][0]);assert not z['cycle']
        for i,p in enumerate(r['pairs']):
            rule=v.rewrite(*p);assert (rule=='gamma-delta')==(i>0);c['inverse_rewrites']+=1
        assert not mixed_pairs(v) and canon(v)==canon(t) and freeports(u)==freeports(v)
        tr=lookup[canon(t)];m=transfer_path(clone(tr['initial']),v,tr['prefix']);c['transported_classification_rewrites']+=len(tr['prefix']);check_result(v,tr,m)
        if key in classes:assert classes[key]==tr['status'];c['duplicate']+=1
        classes[key]=tr['status'];c['records']+=1;c[tr['status']]+=1
    for n in (6,8,10,12):
        for r in read(f'g107_survey_{n}.json')['rows']:standalone(r)
    return dict(stats=dict(c),unique=dict(Counter(classes.values())),cycle_lengths=dict(hist))

def closures():
    data=read('g107_inverse.json');targets=read('g107_target_results.json')['rows'];lookup={canon(clone(r['initial'])):r['status'] for r in targets};c=Counter();rows=[]
    tests=[('target',r['initial']) for r in targets if r['status']=='terminal']
    tests += [('inverse',r['initial']) for i,r in enumerate(data['rows']) if i%97==0 and lookup[canon(clone(r['target']))]=='terminal']
    for n in (6,8,10,12):tests += [('survey',r['initial']) for i,r in enumerate(read(f'g107_survey_{n}.json')['rows']) if i%9==0 and r['status']=='terminal']
    for family,s in tests:
        u=clone(s);a=complete(u,False,limit=12000);b=complete(u,True,limit=12000)
        if a['status']!='closed' or b['status']!='closed':c['budget']+=1;continue
        assert a['normal']==b['normal'] and a['peak']==b['peak'];c['graphs']+=1;c[family]+=1;c['full_states']+=a['states'];c['macro_states']+=b['states'];c['full_edges']+=a['edges'] if 'edges' in a else 0;c['macro_edges']+=b['edges'] if 'edges' in b else 0;c['peak']=max(c['peak'],a['peak'])
        rows.append(dict(family=family,initial=s,full={k:v for k,v in a.items() if k!='normal'},macro={k:v for k,v in b.items() if k!='normal'}))
    return dict(stats=dict(c),rows=rows)

if __name__=='__main__':
    import sys
    f={'replay':replay,'closures':closures}[sys.argv[1]];r=f();write('g107_validation_'+sys.argv[1]+'.json',r);print(r['stats'],r.get('unique'),flush=True)
