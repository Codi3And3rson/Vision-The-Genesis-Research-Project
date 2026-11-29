"""Outgoing sibling closure. A persistent daughter survivor cannot have an
opposite-species sibling surviving on the restored parent's side: their birth
auxiliary wire would be unchanged. Mandatory opposite siblings must therefore
be consumed strictly after birth within the same finite emission period.
"""
from g156_skeleton import *

def mandatory(out):
    result=set()
    for i,j in out:
        for k in ((2,3) if j<2 else (0,1)):
            if (i,k) not in out:result.add((i,k))
    return result

def allocation(order,out,rng):
    bp=[i for i,k in enumerate(order) if k=='M'];allslots=[(i,j) for i in bp for j in range(4)];must=mandatory(out);assign={}
    for sp in ('gamma','delta'):
        consumers=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp[0].upper() else 0)];slots=[s for s in allslots if typ(s)==sp and s not in out];assert len(consumers)==len(slots)
        required=sorted([s for s in slots if s in must],reverse=True);a=[None]*len(consumers);free=set(range(len(a)))
        # Greedy latest-release-first is exact for nested admissible consumer sets.
        for s in required:
            opts=[k for k in sorted(free) if consumers[k]>s[0]]
            if not opts:return None
            j=rng.choice(opts);a[j]=s;free.remove(j)
        rest=[s for s in slots if s not in must];rng.shuffle(rest)
        for j,s in zip(sorted(free),rest):a[j]=s
        assign[sp]=a
    return assign

def check(order,assign,out):
    must=mandatory(out);dead={}
    for sp,a in assign.items():
        consumers=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp[0].upper() else 0)]
        dead.update(zip(map(tuple,a),consumers))
    return all(dead[s]>s[0] for s in must)

def target_search():
    rng=random.Random(156004);stats=collections.defaultdict(collections.Counter);examples={};rows=[]
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);gs=daughter_groups(d);cnt=collections.Counter(d.agents.values());g=cnt['gamma'];dd=cnt['delta'];c=stats[r['id']]
        for M in (max(g,dd),max(g,dd)+2,max(g,dd)+4,max(g,dd)+6):
            A=(M-g)//2;B=(M-dd)//2
            for j in range(1500):
                c['proposals']+=1;order=list('M'*M+'G'*A+'D'*B)
                if j%3==0:rng.shuffle(order)
                elif j%3==1:order=list('M'*M+'G'*A+'D'*B);order[-(A+B):]=rng.sample(order[-(A+B):],A+B) if A+B else []
                else: # all mixed before ann, with randomized assignment of target groups
                    order=list('M'*M+'D'*B+'G'*A)
                part=partition_random(d,gs,rng,M)
                if part is None:c['partition_failed']+=1;continue
                bp=[i for i,k in enumerate(order) if k=='M'];dm={a:(t,j) for t,z in zip(rng.sample(bp,len(part)),part) for j,a in z.items()};out=set(dm.values());a=allocation(order,out,rng)
                if a is None:c['suffix_rejected']+=1;continue
                c['admitted']+=1;assert check(order,a,out);st,ev,m,o=build(order,a);assert set(o)==out;z=solve(st,ev,m,{x:o[s] for x,s in dm.items()},d);c[z['status']]+=1;c.update(z['stats']);row=dict(daughter=r['id'],M=M,order=order,assign=a,daughter_slots=dm,result=z);examples.setdefault(z['status'],row)
                if z['status'] not in ('contradiction_principal','contradiction_daughter','contradiction_cross'):rows.append(row)
            print('target',r['id'],M,dict(c),flush=True)
    return dict(stats={k:dict(v) for k,v in stats.items()},examples=examples,rows=rows)

def small_search():
    rng=random.Random(156005);stats=collections.defaultdict(collections.Counter);examples={};rows=[]
    for M,ng,nd in ((2,2,0),(2,0,2),(3,1,1),(3,3,1),(3,1,3),(4,2,2),(4,4,2),(4,2,4),(5,3,3),(6,4,4),(8,4,4),(10,4,4)):
        A=(M-ng)//2;B=(M-nd)//2;c=stats[f'{M}_{ng}_{nd}']
        for j in range(2500):
            order=list('M'*M+'G'*A+'D'*B)
            if j%2:rng.shuffle(order)
            bp=[i for i,k in enumerate(order) if k=='M'];slots={s:[(i,j) for i in bp for j in range(4) if typ((i,j))==s] for s in ('gamma','delta')};out=set(rng.sample(slots['gamma'],ng)+rng.sample(slots['delta'],nd));c['proposals']+=1;a=allocation(order,out,rng)
            if a is None:c['suffix_rejected']+=1;continue
            c['admitted']+=1;assert check(order,a,out);st,ev,m,o=build(order,a);z=solve(st,ev,m,{j:v for j,v in enumerate(o.values())},None);c[z['status']]+=1;c.update(z['stats']);row=dict(M=M,order=order,assign=a,out=sorted(out),result=z);examples.setdefault(z['status'],row)
            if z['status'] not in ('contradiction_principal','contradiction_cross'):rows.append(row)
        print('small',M,ng,nd,dict(c),flush=True)
    return dict(stats={k:dict(v) for k,v in stats.items()},examples=examples,rows=rows)
if __name__=='__main__':
    z=dict(target=target_search(),small=small_search());dump('g156_closure.json',z)
