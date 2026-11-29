"""Independent arithmetic and nonmixed-event combination audit."""
from g199_research import *
from itertools import combinations
from statistics import median

def compositions(k,n):
    if n==1:
        yield (k,);return
    for i in range(k+1):
        for t in compositions(k-i,n-1):yield (i,)+t

def quota_audit():
    st=Counter()
    for a in ((3,3,0),(2,2,2),(4,3,1),(0,0,2),(1,0,1)):
        for L in (4,6,8):
            groups=collections.defaultdict(set)
            for n in range(L+1):
                for q in compositions(n,6):
                    if not a[2] and (q[3] or q[4] or q[5]):continue
                    b=tuple(a[i]+sum(q[j]*RULE_VECTORS[j][i] for j in range(6)) for i in range(3));st['count_vectors']+=1
                    if min(b)>=0:groups[b].add(q)
            for b in set(groups)|{(0,0,0),(1,1,1),(2,2,0),(3,3,2)}:
                assert set(quotas6(a,b,L))==groups[b];st['inventory_comparisons']+=1
    return dict(st)

def independent_union():
    rows=[]
    for r in read('g199_recovery_24.json')['rows']:
        for x in r['rows']:
            if not x['union'] or x['union']['status']!='quota_impossible':continue
            f=x['frontier'];q=f['quota'];pr=x['propagation'];av=int(pr['available_mask'],16);must=int(pr['mandatory_mask'],16);rm=[int(m,16) for m in f['rule_masks']];ds=[{j for j in range(len(f['events'])) if int(d,16)&(1<<j)} for d in f['deps']];groups=[[i for i in range(len(ds)) if av&rm[k]&(1<<i)] for k in range(1,6)];n=0;minimum=None
            for selected in product(*(combinations(g,q[k]) for k,g in enumerate(groups,1))):
                pick=set(sum((list(s) for s in selected),[]));n+=1;allset=pick|{j for i in pick for j in ds[i]}|{j for j in range(len(ds)) if must&(1<<j)}
                # All mandatory nonmixed ancestors must already be in exact selection.
                if any(j not in pick and not rm[0]&(1<<j) for j in allset):continue
                if any(not av&(1<<j) for j in allset):continue
                mixed=sum(bool(rm[0]&(1<<j)) for j in allset);minimum=mixed if minimum is None else min(minimum,mixed)
            assert minimum is None or minimum>q[0];rows.append(dict(index=r['index'],step=r['step'],quota=q,combinations=n,minimum_mixed=minimum))
    return rows

def density():
    z=read('g199_screen.json');bank=z['branches'];out=[]
    for family in ('binary','epsilon'):
        rs=[r for r in z['rows'] if r['family']==family];v=Counter();cs=collections.defaultdict(list);rules=collections.defaultdict(Counter)
        for r in rs:
            for s in r['splits']:
                e=r['events'][s['step']-1];status=[bank[i]['status'] for i in s['branches']];persistent=sum(i in ('renewing','nonempty_normal') for i in status);typ='nonvanishing' if persistent else 'no_certificate';cs[typ].append(sum(e['cone']));rules[typ][R6[e['rule']]]+=1;v['splits']+=1;v['persistent_events']+=bool(persistent);v['persistent_instances']+=persistent;v['persistent_and_unresolved']+=bool(persistent and 'unresolved' in status);v['two_persistent']+=persistent==2;v['with_extinction']+='extinct' in status
        out.append(dict(family=family,counts=dict(v),cone={k:dict(n=len(a),minimum=min(a),maximum=max(a),median=median(a)) for k,a in cs.items()},split_rules={k:dict(v) for k,v in rules.items()}))
    # Cohort novelty (not global or historical novelty).
    old={canon(ready(r['initial'])) for r in read('g194_evidence.json')['screen']};old.update(canon(ready(r['initial'])) for r in read('g195_screen.json')['grafts']);old.update(canon(ready(r['initial'])) for r in read('g188_screen.json')['rows']);assert not any(canon(ready(r['initial'])) in old for r in z['rows'])
    return dict(rows=out,distinct_prior_cohort_topologies=len(old))

if __name__=='__main__':
    z=dict(quota=quota_audit(),union=independent_union(),density=density());print(json.dumps(z,indent=2));open('g199_math_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
