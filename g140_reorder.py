"""Re-root periodic certificates at randomly reordered native event frontiers."""
import json,random
from g135_identity import clone,State,prepared,canon
from g135_mutants import correspondence
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g140_fingerprint import support,value,weights
from g135_certify import instantiate
import networkx as nx


def run():
    rng=random.Random(140002);out=[]
    fps={r['parent']:r for r in json.load(open('g140_fingerprint.json'))['rows']};ds=[(1,1),(-1,-1),(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1),(-1,-2)]
    for core in json.load(open('g136_cores.json'))['rows']:
        w=core['core'];s={'witness':w,'initial_population':len(w['initial']['agents'])};events,lookup=prepared(s,32);fp=fps[core['id']];T=len(w['trace'])
        for trial in range(8):
            x=State(w['initial']);prefix=[]
            for _ in range([8,16,24,32,40,48,64,80][trial]):
                opts=x.active();t=rng.choice(list(opts));e=lookup[t];x.step(opts[t],e);prefix.append(e)
            st=clone(x.u);oldactive=set(st.active_pairs());K=max([e[0] for e in prefix]+[lookup[t][0] for t in x.active()])+1
            tr=[];ks=[]
            def execute(e):
                q=x.active()[frozenset(events[e])];a,b=(x.u.agents[i] for i in q);ks.append('mixed' if a!=b else a);tr.append(q);x.step(q,e)
            for e in events:
                if e[0]>=K:break
                if e not in x.done:execute(e)
            for k,j in prefix:execute((k+K,j))
            m=correspondence(st,x.u);assert oldactive<=set(tr);c=dict(initial=st.state(),trace=tr,mapping=m);g=phase_graph(fixed_transducer(st,tr,m));assert nx.is_strongly_connected(g)
            vals=[];att=[]
            for d in ds:
                z=support(g,weights(ks,d));v=value(st,d)+z['extra'];assert v==fp['support'][fp['directions'].index(list(d))];y,seq=instantiate(c,z['counts']);assert value(y,d)==v;vals.append(v);att.append(dict(direction=d,maximum=v,sequence=seq,certificate=z))
            out.append(dict(parent=core['id'],trial=trial,prefix=prefix,periods=K,recurrent_period=len(tr),frontier_agents=len(st.agents),support=vals,witness=c,attainments=att))
        print(core['id'],len(out),flush=True)
    return dict(rows=out)
if __name__=='__main__':json.dump(run(),open('g140_reorder.json','w'),indent=2)
