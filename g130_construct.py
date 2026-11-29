"""Construct native lifetime permutations from paired-open endpoint paths.
Abstract routes are pinned before choosing consumer birth slots.  The phase
solver ignores times; UNSAT excludes all timings of that pinned assignment.
"""
from g130_endpoints import *
from g129_abstract import one_species
from g129_synthesis import splice_classes
from concurrent.futures import ProcessPoolExecutor

def route_samples():
    z=read('g129_abstract.json');rng=random.Random(130001);rs=[]
    for r0 in (0,1,2):
        pool=[r for r in z['rows'] if len(r['R'][0])==r0];rng.shuffle(pool)
        for r in pool[:24]:
            B,R=r['B'],r['R'];a=one_species(tuple(B[0]),tuple(R[0]),len(R[1]));b=one_species(tuple(B[1]),tuple(R[1]),len(R[0]));rs.append(dict(Q=r['Q'],B=B,R=R,permutations=[a[2],b[2]]))
    return rs

def encode_route(route,timeout=3000,universal=False,full_ancestry=False):
    # species 0=gamma,1=delta. Consumer 0..5 mixed; 6..11 ann (two per phase).
    # Agent slot variables 0..11, endpoint origin id = 24*species+2*slot+aux.
    L=[];names=[]
    def add(x):L.append('(assert '+x+')')
    def eq(a,b):return f'(= {a} {b})'
    def f(name,args,typ,body):L.append(f'(define-fun {name} ({args}) {typ} {body})')
    def var(s,j):return f'c{s}_{j}'
    for s in (0,1):
        for j in range(12):
            v=var(s,j);L.append(f'(declare-const {v} (_ BitVec 4))');add(f'(bvult {v} #xc)')
            for k in range(12):
                n=f'e{s}_{j}_{k}';names.append(n);L.append(f'(declare-const {n} Bool)');add(eq(n,eq(v,f"#x{k:x}")))
        add('(distinct '+' '.join(var(s,j) for j in range(12))+')')
    # Internal birth-wire partner: opposite species, transpose 2x2 port index.
    f('bp','(x (_ BitVec 6))','(_ BitVec 6)','(concat (bvnot ((_ extract 5 5) x)) ((_ extract 4 2) x) ((_ extract 0 0) x) ((_ extract 1 1) x))')
    def select(s,x):
        z=var(s,5)
        for j in range(4,-1,-1):z=f'(ite (= {x} #b{j:03b}) {var(s,j)} {z})'
        return z
    for s in (0,1):
        for j in range(12):
            v=var(s,j);f(f't{s}_{j}','','(_ BitVec 6)',f'(concat #b{1-s} {select(1-s,f"((_ extract 3 1) {v})")} ((_ extract 0 0) {v}))')
        for k in range(6):
            i=k%2;a=6+2*(k//2);f(f'x{s}_{k}','','(_ BitVec 6)',f'(concat #b{s} {var(s,a)} #b{i})');f(f'y{s}_{k}','','(_ BitVec 6)',f'(concat #b{s} {var(s,a+1)} #b{1-i if s==0 else i})')
    def bp(a):return f'(bp {a})'
    def pair(a,b,s,k):
        x,y=f'x{s}_{k}',f'y{s}_{k}';return OR([AND(eq(bp(a),x),eq(bp(b),y)),AND(eq(bp(a),y),eq(bp(b),x))])
    # Pin abstract route or allow all allocations at once. Path equations
    # force disjointness, since both birth and splice maps are involutions.
    rb={}
    def two(j,gk,dk):
        out=[]
        for gx,gy in [(f'x0_{gk}',f'y0_{gk}'),(f'y0_{gk}',f'x0_{gk}')]:
            for dx,dy in [(f'x1_{dk}',f'y1_{dk}'),(f'y1_{dk}',f'x1_{dk}')]:
                out.append(AND(eq(bp(f't0_{j}'),gx),eq(bp(gy),dx),eq(bp(dy),f't1_{j}')))
        return OR(out)
    if universal:
        for s in (0,1):
            for j in range(3):
                for k in range(6):f(f'p{s}_{j}_{k}','','Bool',pair(f't{s}_{6+2*j}',f't{s}_{7+2*j}',s,k))
                add(OR([f'p{s}_{j}_{k}' for k in range(6)]))
        for j in range(2):
            for gk in range(6):
                for dk in range(6):f(f'r{j}_{gk}_{dk}','','Bool',two(j,gk,dk))
            add(OR([f'r{j}_{gk}_{dk}' for gk in range(6) for dk in range(6)]))
        if full_ancestry:
            for s in (0,1):
                for a in range(3):L.append(f'(declare-const h{s}_{a} (_ BitVec 2))')
                for a in range(3):
                    direct=[f'r{j}_{gk}_{dk}' for j in range(2) for gk in range(6) for dk in range(6) if (gk if s==0 else dk)//2==a]
                    forward=[AND(f'p{s}_{j}_{k}',f'(bvult h{s}_{j} h{s}_{a})') for j in range(3) if j!=a for k in (2*a,2*a+1)]
                    add(OR(direct+forward))
    else:
        for s in (0,1):
            for k,j in zip(route['B'][s],route['permutations'][s]):
                if j<3:add(pair(f't{s}_{6+2*j}',f't{s}_{7+2*j}',s,k))
                else:rb[1-s,route['R'][1-s][j-3]]=(s,k)
        returns=sorted(rb);assert len(returns)==2
        for j,(s,k) in enumerate(returns):
            bs,bk=rb[s,k];assert bs==1-s;add(two(j,k if s==0 else bk,k if s==1 else bk))
    for j in range(2,6):add(eq(bp(f't0_{j}'),f't1_{j}'))
    script='\n'.join(L);status,model=Solver().run(script,names,timeout=timeout);out=dict(route=route,status=status,universal=universal,full_ancestry=full_ancestry)
    if status=='sat':
        vals=[[next(k for k in range(12) if f'e{s}_{j}_{k}' in model) for j in range(12)] for s in (0,1)]
        spec=dict(order=['M']*6+['G']*3+['D']*3,g=vals[0],d=vals[1],delays=[],scaffold=[]);a=audit(spec);assert a['stats']['phase_mismatch']==0;out.update(spec=spec,audit=a)
    return out

def experiment():
    rs=route_samples();rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(encode_route,rs,chunksize=1):
            rows.append(r);stats[r['status']]+=1
            if len(rows)%4==0:write('g130_construct.json',dict(stats=dict(stats),rows=rows));print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=experiment();write('g130_construct.json',z)
