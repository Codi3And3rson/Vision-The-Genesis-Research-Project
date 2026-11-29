"""Native two-sheet covers, period voltage transport and gauge quotient."""
import json, itertools, random
from genesis_kernel import Universe
from g134_demo import mapped,reference
from collections import deque,Counter

def clone(u):return Universe.from_state(u.state() if isinstance(u,Universe) else u)
def wires(u):return sorted((a,b) for a,b in u.wires.items() if a<b)
def setup(core):
    base=clone(core['initial']);base.capacity=10000;base.fuel=1000000
    return base,[tuple(p) for p in core['trace']],{int(a):b for a,b in core['mapping'].items()}
def lift(base,bits):
    u=Universe(capacity=10000,fuel=1000000);labels={(a,s):u.new_agent(typ) for a,typ in sorted(base.agents.items()) for s in range(2)}
    for i,((a,p),(b,q)) in enumerate(wires(base)):
        for s in range(2):u.connect((labels[a,s],p),(labels[b,s^((bits>>i)&1)],q))
    return u,labels

def sweep(base,trace,m,bits,record=False):
    u,labels=lift(base,bits);start=u.state();v=clone(base);tr=[];cross=0
    for p in trace:
        a,b=p
        if v.agents[a]=='delta' and v.agents[b]=='gamma':a,b=b,a
        n=v.next_id;v.rewrite(*p)
        pairs=[]
        for s in range(2):
            x=labels[a,s];y,j=u.wires[x,0];assert j==0 and y in (labels[b,0],labels[b,1]);cross+=y!=labels[b,s];pairs.append(tuple(sorted((x,y))))
        for s,q in enumerate(pairs):
            z=u.next_id;u.rewrite(*q);tr.append(q)
            for i in range(v.next_id-n):labels[n+i,s]=z+i
        for c in p:
            for s in range(2):del labels[c,s]
    end={ (a,s):labels[b,s] for a,b in m.items() for s in range(2)};out=0
    for i,((a,p),(b,q)) in enumerate(wires(base)):
        for s in range(2):
            x=end[a,s];y,j=u.wires[x,p];assert j==q and y in (end[b,0],end[b,1]);d=int(y==end[b,s^1]);
            if s==0:out|=d<<i
            else:assert d==((out>>i)&1)
    return out,cross,(start,tr,u,end) if record else None

def gauge(base,x):
    ws=wires(base);adj={a:[] for a in base.agents}
    for i,((a,p),(b,q)) in enumerate(ws):adj[a].append((b,i));adj[b].append((a,i))
    g={};tree=set()
    for a in sorted(adj):
        if a in g:continue
        g[a]=0;todo=[a]
        for b in todo:
            for c,i in adj[b]:
                if c not in g:g[c]=g[b]^((x>>i)&1);tree.add(i);todo.append(c)
    y=x
    for i,((a,p),(b,q)) in enumerate(ws):y^=(g[a]^g[b])<<i
    return y,g,tree

def xor_map(columns,x):
    y=0
    while x:
        i=(x&-x).bit_length()-1;y^=columns[i];x&=x-1
    return y

def basis(xs):
    b={}
    for x in xs:
        while x:
            i=x.bit_length()-1
            if i in b:x^=b[i]
            else:b[i]=x;break
    return list(b.values())

def analyze(core):
    b,tr,m=setup(core);n=len(wires(b));_,_,tree=gauge(b,0);cols=[]
    for i in range(n):cols.append(gauge(b,sweep(b,tr,m,1<<i)[0])[0])
    # Verify gauge-independence and linearity against native samples.
    rng=random.Random(147);checks=0
    for _ in range(32):
        x=rng.getrandbits(n);y,_,_=sweep(b,tr,m,x);assert gauge(b,y)[0]==xor_map(cols,x)==xor_map(cols,gauge(b,x)[0]);checks+=1
    sub=basis([1<<i for i in range(n) if i not in tree]);ranks=[len(sub)]
    while True:
        new=basis(xor_map(cols,x) for x in sub);ranks.append(len(new))
        if len(new)==len(sub):break
        sub=new
    return dict(wires=n,cycle_dimension=n-len(tree),ranks=ranks,stable_basis=new,columns=cols,checks=checks)

def main():
    rows=[]
    for r in json.load(open('g136_cores.json'))['rows']:
        z=analyze(r['core']);rows.append(dict(id=r['id'],**z));print(r['id'],z['ranks'],flush=True)
    json.dump({'rows':rows},open('g147_cover.json','w'),indent=2)
if __name__=='__main__':main()
