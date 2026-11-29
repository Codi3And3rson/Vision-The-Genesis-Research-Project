"""Generalized endpoint strand partition solver; finite lifetime, binary only."""
from g131_shapes import shape
from g130_construct import *
from itertools import combinations_with_replacement
from concurrent.futures import ProcessPoolExecutor

def classes(M,U):
    # Partition slack/2 among return paths, G paths, D paths, or residual.
    n=M//2; B=M-2*U; assert B>=0 and B%2==0
    groups=[list(range(U)),list(range(M,M+n)),list(range(M+n,2*M))]
    out=set()
    for units in combinations_with_replacement(range(-1,U+M),B//2):
        # -1 residual, other indices refer to eligible paths
        inds=groups[0]+groups[1]+groups[2]; l=[2]*U+[0]*(M-U)+[1]*M
        for x in units:
            if x>=0:l[inds[x]]+=2
        for g in groups:
            vals=sorted([l[j] for j in g],reverse=True)
            for j,v in zip(g,vals):l[j]=v
        out.add(tuple(l))
    return sorted(out)

def query(M,U,lengths,require='both',timeout=5000,pin=None,partition=None,strong=False,compact=True):
    n=M//2;N=2*M;w=(N-1).bit_length();p=w-1;vwidth=w+2
    bv=lambda x,b:f'(_ bv{x} {b})'
    L=[];names=[]
    def add(x):L.append('(assert '+x+')')
    def eq(a,b):return f'(= {a} {b})'
    def f(name,args,typ,body):L.append(f'(define-fun {name} ({args}) {typ} {body})')
    def var(s,j):return f'c{s}_{j}'
    for s in (0,1):
        for j in range(N):
            v=var(s,j);L.append(f'(declare-const {v} (_ BitVec {w}))')
            if N<2**w:add(f'(bvult {v} {bv(N,w)})')
            for k in range(N):
                name=f'e{s}_{j}_{k}';names.append(name);L.append(f'(declare-const {name} Bool)');add(eq(name,eq(v,bv(k,w))))
            if pin:add(eq(v,bv(pin[('g','d')[s]][j],w)))
        add('(distinct '+' '.join(var(s,j) for j in range(N))+')')
        if not pin:
            for j in range(M,N,2):add(f'(bvult {var(s,j)} {var(s,j+1)})')
            for j in range(n-1):
                if lengths[M+s*n+j]==lengths[M+s*n+j+1]:add(f'(bvult {var(s,M+2*j)} {var(s,M+2*j+2)})')
    f('bp',f'(x (_ BitVec {vwidth}))',f'(_ BitVec {vwidth})',f'(concat (bvnot ((_ extract {w+1} {w+1}) x)) ((_ extract {w} 2) x) ((_ extract 0 0) x) ((_ extract 1 1) x))')
    def select(s,x):
        z=var(s,M-1)
        for j in range(M-2,-1,-1):z=f'(ite (= {x} {bv(j,p)}) {var(s,j)} {z})'
        return z
    for s in (0,1):
        for j in range(N):
            v=var(s,j);f(f't{s}_{j}','',f'(_ BitVec {vwidth})',f'(concat #b{1-s} {select(1-s,f"((_ extract {w-1} 1) {v})")} ((_ extract 0 0) {v}))')
        for k in range(M):
            i=k%2;a=M+2*(k//2);f(f'x{s}_{k}','',f'(_ BitVec {vwidth})',f'(concat #b{s} {var(s,a)} #b{i})');f(f'y{s}_{k}','',f'(_ BitVec {vwidth})',f'(concat #b{s} {var(s,a+1)} #b{1-i if s==0 else i})')
    ends=[(f't0_{j}',f't1_{j}') for j in range(M)]+[(f't{s}_{M+2*j}',f't{s}_{M+2*j+1}') for s in range(2) for j in range(n)]
    # Adjacent mixed relabeling symmetry only within identical path-length groups.
    if not pin and not compact:
        def cat(v):return v[0] if len(v)==1 else '(concat '+v[0]+' '+cat(v[1:])+')'
        lhs=cat([var(s,j) for s in range(2) for j in range(N)])
        for a in range(M-1):
            b=a+1
            if lengths[a]!=lengths[b]:continue
            rhs=[]
            for s,j in product(range(2),range(N)):
                v=var(s,b if j==a else a if j==b else j);hi=f'((_ extract {w-1} 1) {v})';lo=f'((_ extract 0 0) {v})'
                rhs.append(f'(concat (ite (= {hi} {bv(a,p)}) {bv(b,p)} (ite (= {hi} {bv(b,p)}) {bv(a,p)} {hi})) {lo})')
            add(f'(bvule {lhs} {cat(rhs)})')
    arcs={}
    for j,((x,y),length) in enumerate(zip(ends,lengths)):
        cur=x;vis=[]
        for i in range(length):
            v=f'v{j}_{i}';L.append(f'(declare-const {v} (_ BitVec {vwidth}))');add(eq(v,f'(bp {cur})'));vis.append(v);cur=f'w{j}_{i}';L.append(f'(declare-const {cur} (_ BitVec {vwidth}))');ss=(0 if j<M+n else 1)^(i%2)
            add(OR([AND(eq(v,f'{t}{ss}_{k}'),eq(cur,f'{u}{ss}_{k}')) for k in range(M) for t,u in [('x','y'),('y','x')]]))
        add(eq(f'(bp {cur})',y))
        for a in range(M):
            s,k=divmod(a,n);arcs[a+M,j]=OR([eq(v,f'{t}{s}_{2*k+i}') for v in vis for t in ('x','y') for i in (0,1)])
    rank=(M-1).bit_length()
    if require in ('cover','both'):
        for j in range(U,M):L.append(f'(declare-const m{j} (_ BitVec {rank}))')
        for j in range(U,M):
            pred=[]
            for s,a in product(range(2),range(M)):
                if a==j:continue
                arc=eq(f'((_ extract {w-1} 1) {var(s,j)})',bv(a,p));pred.append(arc if a<U else AND(arc,f'(bvult m{a} m{j})'))
            add(OR(pred))
    if require in ('ancestry','both'):
        for a in range(M,N):L.append(f'(declare-const h{a} (_ BitVec {rank}))')
        for a in range(M,N):add(OR([arcs[a,j] for j in range(U)]+[AND(arcs[a,j],f'(bvult h{j} h{a})') for j in range(M,N) if j!=a]))
    # All birth dependencies are known from consumed agent slots, and from every
    # auxiliary origin on the principal strand. For strong connectivity it is
    # sufficient to use the exact full endpoint graph, not a subgraph.
    if partition is not None:
        same=eq(f'((_ extract {w-1} 1) {var(0,0)})',f'((_ extract {w-1} 1) {var(1,0)})')
        add(same if partition=='same' else '(not '+same+')')
    if strong or pin:
        # Construct exact birth-to-event arcs: terminal origin, child birth,
        # and both endpoints of each traversed splice. The two sides of a
        # birth edge share their mixed birth phase.
        full={}
        for j,((x,y),length) in enumerate(zip(ends,lengths)):
            if j<M: child=[var(0,j),var(1,j)]
            else:
                ss=(j-M)//n;k=(j-M)%n;child=[var(ss,M+2*k),var(ss,M+2*k+1)]
            origins=[x]+[f'w{j}_{i}' for i in range(length)]
            for a in range(M):
                full[a,j]=OR([eq(f'((_ extract {w-1} 1) {v})',bv(a,p)) for v in child]+[eq(f'((_ extract {w} 2) {v})',bv(a,p)) for v in origins])
            for a in range(M,N):full[a,j]=arcs[a,j]
        if pin:
            expected=set(map(tuple,shape(pin)['edges']))
            for pair,arc in full.items():add(arc if pair in expected else '(not '+arc+')')
        if strong and compact:
            # Only mutual reach of return entries is needed once cover and ancestry hold.
            assert require=='both'
            rw=N.bit_length(); zero=bv(0,rw)
            for root in range(U):
                for j in range(N):
                    L.append(f'(declare-const r{root}_{j} (_ BitVec {rw}))')
                add(eq(f'r{root}_{root}',bv(1,rw)))
                for j in range(U):
                    if j!=root:add(f'(not (= r{root}_{j} {zero}))')
                for j in range(N):
                    if j==root:continue
                    v=f'r{root}_{j}'
                    add(OR([eq(v,zero)]+[AND(full[a,j],f'(not (= r{root}_{a} {zero}))',f'(bvult r{root}_{a} {v})') for a in range(N) if a!=j]))
        elif strong:
            rw=(N-1).bit_length()
            for j in range(N):
                for prefix in ('fw','bw'):L.append(f'(declare-const {prefix}{j} (_ BitVec {rw}))')
            add(eq('fw0',bv(0,rw)));add(eq('bw0',bv(0,rw)))
            for j in range(1,N):
                add(OR([AND(full[a,j],f'(bvult fw{a} fw{j})') for a in range(N) if a!=j]))
                add(OR([AND(full[j,a],f'(bvult bw{a} bw{j})') for a in range(N) if a!=j]))
    status,model=Solver().run('\n'.join(L),names,timeout=timeout);out=dict(M=M,U=U,lengths=lengths,require=require,status=status,timeout_ms=timeout,partition=partition,strong=strong,compact=compact)
    if status=='sat':
        vals=[[next(k for k in range(N) if f'e{s}_{j}_{k}' in model) for j in range(N)] for s in (0,1)]
        spec=dict(order=['M']*M+['G']*n+['D']*n,g=vals[0],d=vals[1],delays=[],scaffold=[]);z=shape(spec);assert z and len(z['entries'])==U;assert [v for _,v in z['lengths']]==list(lengths)
        if require in ('cover','both'):assert z['covered_creation']==M
        if require in ('ancestry','both'):assert z['covered_ann']==M
        if strong:
            import networkx as nx
            assert nx.is_strongly_connected(nx.DiGraph(z['edges']))
        out.update(spec=spec,result=z)
    return out

def task(x):return query(*x)


if __name__=='__main__':
    jobs=[(8,2,l,'both',6000,None,None,True,True) for l in classes(8,2)]
    # Larger-period exploratory classes: smallest total principal length, and longest return.
    for U in (2,3):
        c=classes(10,U);jobs.extend((10,U,l,'both',4000,None,None,True,True) for l in (c[0],c[-1]))
    rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(task,jobs,chunksize=1):
            rows.append(r);print(r['M'],r['U'],r['lengths'],r['status'],flush=True);write('g134_solver.json',dict(rows=rows))
