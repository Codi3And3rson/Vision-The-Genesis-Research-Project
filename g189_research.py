"""G-189: component-local first-split graph. Native rewrites only after initialization."""
from g188_research import *
from hashlib import sha256

def key(u):
    return sha256(repr(canon(u)).encode()).hexdigest()

def segment(initial,roundcap=64,popcap=256):
    u=Universe.from_state(initial);u.capacity=10000;u.fuel=1000000;initial=u.state()
    trace=[];rounds=0;history={};status='round_cap';cycle=None;peak=len(u.agents)
    # At every event boundary the first split is detected. Complete-round recurrence
    # is checked at round boundaries only; no recurrence inferred from coarse signatures.
    for r in range(roundcap+1):
        if len(u.agents)<=48:
            k=canon(u)
            if k in history:
                status='cycle';cycle=history[k];break
            history[k]=len(trace)
        ps=u.active_pairs()
        if not ps:status='normal' if u.agents else 'extinct';break
        if r==roundcap:break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        rounds+=1
        for p in ps:
            u.rewrite(*p);trace.append(list(p));peak=max(peak,len(u.agents));cs=components(u)
            if len(cs)!=1:
                status='split' if cs else 'extinct';break
        if status in ('split','extinct'):break
    return dict(initial=initial,trace=trace,final=u.state(),status=status,cycle_start=cycle,rounds=rounds,peak=peak)

def run(roundcap=64,popcap=256,maxnodes=1200):
    s=read('g188_screen.json');nodes=[];cache={};roots=[]
    def intern(u):
        k=canon(u)
        if k not in cache:
            cache[k]=len(nodes);nodes.append(dict(initial=u.state(),key=key(u)))
        return cache[k]
    for i,r in enumerate(s['rows']):
        if r['status'] not in ('round_cap','population_cap'):continue
        u=Universe.from_state(r['final']);roots.append(dict(index=i,parts=[intern(component(u,ids)) for ids in components(u)]))
    seed_count=len(nodes);print('seed branches',seed_count, 'incidences',sum(len(r['parts']) for r in roots),flush=True)
    for i in range(maxnodes):
        if i>=len(nodes):break
        n=nodes[i];z=segment(n['initial'],roundcap,popcap);n.update(z);n['children']=[]
        if n['status']=='split':
            u=Universe.from_state(n['final']);n['children']=[intern(component(u,ids)) for ids in components(u)]
        if i%50==0:print('node',i,'total',len(nodes),n['status'],flush=True)
    for n in nodes:
        if 'status' not in n:n.update(status='node_cap',children=[])
    return dict(roots=roots,nodes=nodes,seed_count=seed_count,roundcap=roundcap,popcap=popcap,maxnodes=maxnodes)

def classify_graph(z):
    # Each solved node has a lower/upper bound on simultaneous nonvanishing descendants.
    # A split's child counts add; finite fixed-point propagation only.
    nodes=z['nodes'];bounds=[]
    for n in nodes:
        if n['status']=='extinct':bounds.append([0,0])
        elif n['status'] in ('normal','cycle'):bounds.append([1,1])
        else:bounds.append([0,None])
    for _ in range(len(nodes)+1):
        changed=False
        for i,n in enumerate(nodes):
            if n['status']!='split':continue
            lo=sum(bounds[j][0] for j in n['children']);hi=None if any(bounds[j][1] is None for j in n['children']) else sum(bounds[j][1] for j in n['children'])
            # Prevent unbounded iterations in productive graph cycles; handle separately.
            if lo>len(nodes):lo=len(nodes)
            if bounds[i]!=[lo,hi]:bounds[i]=[lo,hi];changed=True
        if not changed:break
    def reachable(start):
        seen=set();stack=[start]
        while stack:
            i=stack.pop()
            if i in seen:continue
            seen.add(i);stack.extend(nodes[i]['children'])
        return seen
    cyc=[]
    for i,n in enumerate(nodes):
        if n['status']=='split' and any(i in reachable(j) for j in n['children']):cyc.append(i)
    rows=[]
    for r in z['roots']:
        b=[bounds[j] for j in r['parts']];rows.append(dict(index=r['index'],lower=sum(x[0] for x in b),upper=None if any(x[1] is None for x in b) else sum(x[1] for x in b)))
    return dict(bounds=bounds,roots=rows,split_cycle_nodes=cyc)

if __name__=='__main__':
    z=run();z['classification']=classify_graph(z);open('g189_branches.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print('status',collections.Counter(n['status'] for n in z['nodes']));print('bounds',collections.Counter((x['lower'],x['upper']) for x in z['classification']['roots']));print('cycles',z['classification']['split_cycle_nodes'])
