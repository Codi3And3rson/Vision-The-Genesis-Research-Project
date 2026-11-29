"""Standard-library replay: three sources, three withholding/release cycles each, native pulse."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
from g134_demo import reference
from g064_recurrence import rooted
ROOT=Path(__file__).resolve().parent

def load(f):return json.loads((ROOT/f).read_text())
def edge(a,b):return tuple(sorted((a,b)))
class State:
    def __init__(self,root):self.u=Universe.from_state(root);self.token={a:('initial',a) for a in self.u.agents};self.done=set()
    def active(self):return {frozenset(self.token[a] for a in p):p for p in self.u.active_pairs()}
    def step(self,p,e):
        n=self.u.next_id;self.u.rewrite(*p)
        for a in p:del self.token[a]
        for i,a in enumerate(range(n,self.u.next_id)):self.token[a]=('birth',*e,i)
        self.done.add(e)
    def graph(self):return ({v:self.u.agents[a] for a,v in self.token.items()},frozenset(edge((self.token[a],i),(self.token[b],j)) for (a,i),(b,j) in self.u.wires.items() if (a,i)<(b,j)))

def main():
    r=next(x for x in load('g149_routing.json')['rows'] if x['id']=='264' and x['mode']=='symmetric');w=next(x['witness'] for x in load('g148_cover.json')['representatives'] if x['id']=='264' and x['mode']=='symmetric');T=r['period'];N=len(Universe.from_state(w['initial']).agents);ev,_=reference(dict(witness=w,initial_population=N),24);lookup={frozenset(p):e for e,p in ev.items()};rng=random.Random(149);out=[]
    for x in r['results']:
        s=State(w['initial']);ref=State(w['initial']);src=x['source'];rows=[]
        for c in x['cycles']:
            K,end=c['start_period'],c['end_period'];blocked=(K,src);assert frozenset(ev[blocked]) in s.active();n=0;peak=len(s.u.agents)
            while True:
                ps=s.active();choices=[p for p in ps if lookup[p]!=blocked]
                if not choices:assert len(ps)==1 and lookup[next(iter(ps))]==blocked;break
                p=rng.choice(choices);s.step(ps[p],lookup[p]);n+=1;peak=max(peak,len(s.u.agents));assert n<=c['withheld_steps'] and peak<=156
            assert n==c['withheld_steps'];s.step(s.active()[frozenset(ev[blocked])],blocked);rest=1
            for k in range(K,end):
                for j in range(T):
                    e=(k,j);p=frozenset(ev[e]);
                    if e not in s.done:s.step(s.active()[p],e);rest+=1;peak=max(peak,len(s.u.agents))
                    ref.step(ref.active()[p],e)
            assert rest==c['release_steps'] and s.graph()==ref.graph() and peak<=156 and len(s.u.agents)==N
            rows.append(dict(withheld_steps=n,release_steps=rest,peak=peak,exact_restoration=True))
        out.append(dict(source=src,cycles=rows))
    p=next(x for x in load('g149_pulse.json')['rows'] if x['id']=='264' and x['source']==0 and x['kind']=='latent_gamma');u=Universe.from_state(p['root']);peak=len(u.agents)
    for q in p['trace']:u.rewrite(*q);peak=max(peak,len(u.agents));assert peak<=p['bound']
    v=Universe.from_state(p['output']);assert (u.agents,u.wires)==(v.agents,v.wires)
    print(json.dumps(dict(parent='264',degree=3,period=T,arrival_matrix=r['arrival_matrix'],return_permutations=r['route_group_size'],cycles=out,pulse=dict(kind=p['kind'],steps=len(p['trace']),peak=peak,bound=p['bound'],exact_replay=True)),indent=2))
if __name__=='__main__':main()
