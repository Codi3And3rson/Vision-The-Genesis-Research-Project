"""Port and symbol variants around the protected five-helper control."""
from g081_handoff import *
from g080_encodings import audit as two_audit
from g077_synthesis import calibration
from itertools import permutations

def run():
    base=calibration();helpers=(3,4,5,11,12);perms=[(None,(0,1,2))]+[(h,p) for h in helpers for p in permutations(range(3)) if p!=(0,1,2)];total=Counter();rows=[];witnesses=[]
    for roles in [('delta','gamma'),('gamma','delta'),('delta','delta')]:
        for kinds in product(('gamma','delta'),repeat=5):
            for h,p in perms:
                u=Universe(capacity=24,fuel=20);types=dict(base.agents);types[1],types[2]=roles;types.update(zip(helpers,kinds))
                for i in sorted(types):u.new_agent(types[i])
                for a,b in base.wires.items():
                    if a>b:continue
                    def perm(q):return (q[0],p[q[1]]) if q[0]==h else q
                    u.connect(perm(a),perm(b))
                a=two_audit(u,limit=250);c=a['counts'];total.update(c);total['states']+=a['states'];total['configurations']+=1
                bad=c.get('unsafe_prefix',0)+c.get('terminal_reject',0);good=c.get('strict',0)
                total['rejected']+=bool(bad);total['inconclusive']+=not bad and good!=sum(c.values());total['all_strict']+=bool(good and good==sum(c.values()));total['any_strict']+=bool(good)
                row=dict(roles=roles,kinds=kinds,helper=h,permutation=p,counts=c,states=a['states']);rows.append(row)
                if good:witnesses.append(dict(row=row,audit=a));print('POSITIVE',row,flush=True)
    return dict(summary=dict(total),rows=rows,witnesses=witnesses)
if __name__=='__main__':
    r=run();(ROOT/'g081_two_role.json').write_text(json.dumps(r,separators=(',',':'))+'\n');print(r['summary'])
