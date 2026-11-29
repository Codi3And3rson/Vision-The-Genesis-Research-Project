"""Binary event causality via labeled boundary paths; observer only."""
from g118_fair import Run, Tokens
from g118_cycle import *
from g114_return import correspondence, verify_mapping

def edge(a,b):return tuple(sorted((a,b)))
class Causal:
    def __init__(self,u):
        self.u=clone(u);self.labels={edge(a,b):frozenset() for a,b in u.wires.items() if a<b};self.parents=[];self.anc=[];self.events=[]
    def reduce(self,s):
        s=set(s);return frozenset(s-set().union(*(self.anc[i] for i in s))) if s else frozenset()
    def step(self,p):
        u=self.u;a,b=sorted(p);e=len(self.events);assert (a,b) in u.active_pairs();k,l=u.agents[a],u.agents[b];n=u.next_id;dead={a,b};bd={(x,i) for x in dead for i in (1,2)}
        par=self.reduce(self.labels[edge((a,0),(b,0))]);self.parents.append(par);self.anc.append(frozenset(par|set().union(*(self.anc[i] for i in par if i>=0))));self.events.append((a,b))
        graph=nx.MultiGraph();graph.add_nodes_from(bd);new={xy:s for xy,s in self.labels.items() if not any(x[0] in dead for x in xy)}
        for x in bd:
            y=u.wires.get(x)
            if y is not None and (y not in bd or x<y):graph.add_edge(x,y,s=self.labels[edge(x,y)])
        if k==l:
            for i,j in (((1,2),(2,1)) if k=='gamma' else ((1,1),(2,2))):graph.add_edge((a,i),(b,j),s={e})
        else:
            if k=='delta':a,b=b,a
            for x,y in zip(((a,1),(a,2),(b,1),(b,2)),range(n,n+4)):graph.add_edge(x,(y,0),s={e})
            for x,y in (((n,1),(n+2,1)),((n,2),(n+3,1)),((n+1,1),(n+2,2)),((n+1,2),(n+3,2))):new[edge(x,y)]=frozenset({e})
        for comp in nx.connected_components(graph):
            ends=sorted(comp-bd);assert len(ends)<=2
            if len(ends)==2:
                tags=set().union(*(d['s'] for _,_,d in graph.subgraph(comp).edges(data=True)));new[edge(*ends)]=self.reduce(tags)
        u.rewrite(*p);assert set(new)=={edge(x,y) for x,y in u.wires.items() if x<y};self.labels=new
        return par

def trace_data(u,trace):
    c=Causal(u);tokens=Tokens(u);r=Run(u,tokens)
    for p in trace:c.step(tuple(p));r.step(tuple(p));assert c.u.agents==r.u.agents and c.u.wires==r.u.wires
    return c,tokens,r

def ready(r,e):
    inv={v:k for k,v in r.ids.items()};return all(a in inv for a in e) and tuple(sorted(inv[a] for a in e)) in r.u.active_pairs()

def verify_trace(u,trace,seed,orders=3,omissions=True):
    c,tokens,r=trace_data(u,trace);rng=random.Random(seed);stats=Counter();N=len(trace)
    for trial in range(orders):
        v=Run(u,tokens);todo=set(range(N));done=set()
        while todo:
            actual={i for i in todo if ready(v,r.events[i])};pred={i for i in todo if c.parents[i]<=done};assert actual==pred,(actual,pred);stats['frontiers']+=1;stats['frontier_options']+=len(todo)
            i=rng.choice(sorted(pred));v.execute(r.events[i]);todo.remove(i);done.add(i);stats['reordered_events']+=1
        assert v.graph()==r.graph();stats['orders']+=1
    if omissions:
        for blocked in range(N):
            v=Run(u,tokens);todo=set(range(N))-{blocked};done=set()
            while True:
                actual={i for i in todo if ready(v,r.events[i])};pred={i for i in todo if c.parents[i]<=done};assert actual==pred
                if not pred:break
                i=min(pred);v.execute(r.events[i]);todo.remove(i);done.add(i);stats['omission_events']+=1
            assert done=={i for i in range(N) if i!=blocked and blocked not in c.anc[i]};stats['omissions']+=1
    stats['events']=N;stats['direct_arcs']=sum(map(len,c.parents));stats['ancestor_arcs']=sum(map(len,c.anc));stats['multi_parent']=sum(len(x)>1 for x in c.parents)
    return dict(stats=dict(stats),parents=[sorted(x) for x in c.parents],events=r.events)

def survey():
    rows=[];stats=Counter()
    for i,r in enumerate(read('g118_survey.json')['rows']):
        u=clone(r['initial']);trace=r['path']['trace'];z=verify_trace(u,trace,119000+i);stats.update(z['stats']);stats['roots']+=1;rows.append(dict(index=i,**z))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=survey();write('g119_causal.json',z);print(z['stats'],flush=True)
