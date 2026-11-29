"""Bit-vector endpoint path solver with exact parity/length budget.
Modes: base = residual two splices, long_ann = one 3-splice annihilation,
long_mix = one 4-splice return. No timing assumptions. A SAT result is abstract.
"""
from g130_construct import *
from g131_shapes import shape

def query(mode='base',require='both',timeout=20000,pin=None):
    L=[];names=[]
    def add(x):L.append('(assert '+x+')')
    def eq(a,b):return f'(= {a} {b})'
    def f(name,args,typ,body):L.append(f'(define-fun {name} ({args}) {typ} {body})')
    def var(s,j):return f'c{s}_{j}'
    for s in (0,1):
        for j in range(12):
            v=var(s,j);L.append(f'(declare-const {v} (_ BitVec 4))');add(f'(bvult {v} #xc)')
            for k in range(12):
                n=f'e{s}_{j}_{k}';names.append(n);L.append(f'(declare-const {n} Bool)');add(eq(n,eq(v,f'#x{k:x}')))
            if pin:add(eq(v,f'#x{pin[("g","d")[s]][j]:x}'))
        add('(distinct '+' '.join(var(s,j) for j in range(12))+')')
        if not pin:
            for j in range(6,12,2):add(f'(bvult {var(s,j)} {var(s,j+1)})')
            for j in (6,8):add(f'(bvult {var(s,j)} {var(s,j+2)})')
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
    # A total symbolic splice function, with invalid endpoints mapped to 63.
    # 63 is not a valid origin: valid lower five bits are <24.
    body='#b111111'
    for s,k in product(range(2),range(6)):
        x,y=f'x{s}_{k}',f'y{s}_{k}';body=f'(ite (= v {x}) {y} (ite (= v {y}) {x} {body}))'
    f('sp','(v (_ BitVec 6))','(_ BitVec 6)',body)
    # Map target event to its two principal origin endpoints.
    ends=[(f't0_{j}',f't1_{j}') for j in range(6)]+[(f't{s}_{6+2*j}',f't{s}_{7+2*j}') for s in range(2) for j in range(3)]
    lengths=[2,2,0,0,0,0]+[1]*6
    # Symmetry: exceptional return is 0; exceptional annihilation is split by species.
    if mode=='long_mix':lengths[0]=4
    elif mode=='long_g':lengths[6]=3
    elif mode=='long_d':lengths[9]=3
    # Sorting all ann pairs is not valid if a specific ann must be exceptional.
    # Remove pair-order symmetry for exceptional species (inner pair swap remains valid).
    if mode in ('long_g','long_d') and not pin:
        s=0 if mode=='long_g' else 1
        for j in (6,8):L.remove('(assert '+f'(bvult {var(s,j)} {var(s,j+2)})'+')')
    if not pin:
        if mode in ('long_g','long_d'):
            ss=0 if mode=='long_g' else 1
            add(f'(bvult {var(ss,8)} {var(ss,10)})')
        # Simultaneous birth/consumer phase relabelings preserve every path equation.
        # A lex-minimal representative obeys these comparisons and the pair ordering.
        def cat(v):
            return v[0] if len(v)==1 else '(concat '+v[0]+' '+cat(v[1:])+')'
        lhs=cat([var(s,j) for s in range(2) for j in range(12)])
        for a,b in [(2,3),(3,4),(4,5)]+([] if mode=='long_mix' else [(0,1)]):
            rhs=[]
            for s,j in product(range(2),range(12)):
                v=var(s,b if j==a else a if j==b else j);hi=f'((_ extract 3 1) {v})';lo=f'((_ extract 0 0) {v})'
                rhs.append(f'(concat (ite (= {hi} #b{a:03b}) #b{b:03b} (ite (= {hi} #b{b:03b}) #b{a:03b} {hi})) {lo})')
            add(f'(bvule {lhs} {cat(rhs)})')
    arcs={}
    for j,((x,y),n) in enumerate(zip(ends,lengths)):
        cur=x;vis=[]
        for i in range(n):
            v=f'v{j}_{i}';L.append(f'(declare-const {v} (_ BitVec 6))');add(eq(v,f'(bp {cur})'));vis.append(v);cur=f'w{j}_{i}';L.append(f'(declare-const {cur} (_ BitVec 6))');ss=(0 if j<6 or 6<=j<9 else 1)^(i%2);add(OR([AND(eq(v,f'{t}{ss}_{k}'),eq(cur,f'{u}{ss}_{k}')) for k in range(6) for t,u in [('x','y'),('y','x')]]))
        add(eq(f'(bp {cur})',y))
        for a in range(6):
            s,k=divmod(a,3);arcs[a+6,j]=OR([eq(v,f'{t}{s}_{2*k+i}') for v in vis for t in ('x','y') for i in (0,1)])
    # All creation coverage follows exactly from reachability along immediate birth edges.
    if require in ('cover','both'):
        for j in range(2,6):L.append(f'(declare-const m{j} (_ BitVec 3))')
        for j in range(2,6):
            pred=[]
            for s,a in product(range(2),range(6)):
                if a==j:continue
                arc=eq(f'((_ extract 3 1) {var(s,j)})',f'#b{a:03b}');pred.append(arc if a<2 else AND(arc,f'(bvult m{a} m{j})'))
            add(OR(pred))
    if require in ('ancestry','both'):
        for a in range(6,12):L.append(f'(declare-const h{a} (_ BitVec 3))')
        for a in range(6,12):add(OR([arcs[a,j] for j in (0,1)]+[AND(arcs[a,j],f'(bvult h{j} h{a})') for j in range(6,12) if j!=a]))
    status,model=Solver().run('\n'.join(L),names,timeout=timeout);out=dict(mode=mode,require=require,status=status)
    if status=='sat':
        vals=[[next(k for k in range(12) if f'e{s}_{j}_{k}' in model) for j in range(12)] for s in (0,1)]
        spec=dict(order=['M']*6+['G']*3+['D']*3,g=vals[0],d=vals[1],delays=[],scaffold=[]);z=shape(spec);assert z and len(z['entries'])==2;assert [v for _,v in z['lengths']]==lengths
        if require in ('cover','both'):assert z['covered_creation']==6
        if require in ('ancestry','both'):assert z['covered_ann']==6
        out.update(spec=spec,result=z)
    return out
if __name__=='__main__':
    import sys
    mode,req=sys.argv[1:3];z=query(mode,req,int(sys.argv[3]));write(f'g131_lex_{mode}_{req}.json',z);print(mode,req,z['status'],flush=True)
