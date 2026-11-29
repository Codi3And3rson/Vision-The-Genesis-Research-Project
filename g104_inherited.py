from g104_defects import *
import glob

def audit():
    rows=[];counts=Counter();profiles=Counter()
    for f in sorted(glob.glob('g103_carried_*.json')):
        for r in read(f):
            u=fresh(r['initial']);i,j=r['repeat'];keys=[canon(u)];peak=len(u.agents);record=[];rules=Counter();binary='epsilon' not in u.agents.values()
            counts['records']+=1;counts['binary_records' if binary else 'epsilon_records']+=1
            def obs():
                if not binary:return None
                d,f=defect(u);assert min(d)>0;counts['binary_state_visits']+=1;profiles[d]+=1
                return list(d)
            record.append(obs())
            for p in r['pairs']:
                if binary:check_edge(u,p)
                rule=u.rewrite(*p);rules[rule]+=1;keys.append(canon(u));peak=max(peak,len(u.agents));record.append(obs());counts['rewrites']+=1
            assert keys[i]==keys[j] and peak==r['peak']
            if binary:assert record[i]==record[j]
            rows.append(dict(group=r['group'],index=r['index'],binary=binary,defects=record if binary else None,repeat=r['repeat'],rules=dict(rules)))
    return dict(counts=dict(counts),profiles=[dict(defects=k,visits=v) for k,v in sorted(profiles.items())],rows=rows)
if __name__=='__main__':
    r=audit();write('g104_inherited.json',r);print(r['counts']);print(r['profiles'])
