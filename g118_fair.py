"""Finite constructive tests of fair cofinality, using exact event identities."""
from g118_cycle import *

class Tokens:
    def __init__(self,u):self.table={};self.next=max(u.agents,default=0)+1
    def child(self,event,slot):
        k=(event,slot)
        if k not in self.table:self.table[k]=self.next;self.next+=1
        return self.table[k]

class Run:
    def __init__(self,u,tokens):self.u=clone(u);self.ids={a:a for a in u.agents};self.tokens=tokens;self.events=[]
    def step(self,p):
        event=tuple(sorted(self.ids[a] for a in p));start=self.u.next_id;self.u.rewrite(*p)
        for a in p:del self.ids[a]
        for i,a in enumerate(range(start,self.u.next_id)):self.ids[a]=self.tokens.child(event,i)
        assert event not in self.events;self.events.append(event);return event
    def execute(self,event):
        inv={v:k for k,v in self.ids.items()};p=tuple(sorted(inv[a] for a in event));assert p in self.u.active_pairs();return self.step(p)
    def graph(self):return ({self.ids[a]:k for a,k in self.u.agents.items()},{((self.ids[a],p),(self.ids[b],q)) for (a,p),(b,q) in self.u.wires.items()})

def cofinal(u,trace,seed):
    tokens=Tokens(u);target=Run(u,tokens)
    for p in trace:target.step(p)
    assert mixed_cycle(target.u);wanted=set(target.events);fair=Run(u,tokens);rng=random.Random(seed);epochs=[];first=None
    for i in range(64):
        ps=fair.u.active_pairs();assert ps;rng.shuffle(ps);ev=[]
        for p in ps:
            ev.append(fair.step(p))
            if first is None and mixed_cycle(fair.u):first=len(fair.events)
        epochs.append(ev)
        if wanted<=set(fair.events):break
        if len(fair.u.agents)>512:break
    if not wanted<=set(fair.events):return dict(status='budget',target=target.events,epochs=epochs)
    assert first is not None
    reordered=Run(u,tokens)
    for e in target.events:reordered.execute(e)
    assert reordered.graph()==target.graph()
    for e in fair.events:
        if e not in wanted:reordered.execute(e);assert mixed_cycle(reordered.u)
    assert reordered.graph()==fair.graph()
    return dict(status='verified',target=target.events,epochs=epochs,first_cycle=first,steps=len(fair.events),reordered_steps=len(fair.events)-len(wanted),terminal=fair.u.state())

def experiment():
    c=Counter();rows=[];selected=Counter()
    for r in read('g118_survey.json')['rows']:
        if r['path']['status']!='growth':continue
        k=(r['n'],r['mode'])
        if selected[k]>=8:continue
        selected[k]+=1;u=clone(r['initial']);z=cofinal(u,r['path']['trace'],118200+len(rows));c[z['status']]+=1;c['roots']+=1;c['target_steps']+=len(z['target']);c['epochs']+=len(z['epochs']);c['fair_steps']+=sum(map(len,z['epochs']));c['reordered_steps']+=z.get('reordered_steps',0);c['max_first_cycle']=max(c['max_first_cycle'],z.get('first_cycle',0));rows.append(dict(initial=u.state(),trace=r['path']['trace'],result=z))
    return dict(stats=dict(c),rows=rows)
if __name__=='__main__':
    r=experiment();write('g118_fair.json',r);print(r['stats'])
