"""Schedule reduction and fair-cycle cofinality certificates."""
from g165_research import *

def schedules(root,depth,sleep=False):
    stats=collections.Counter();out=set()
    def dfs(u,dep,c,k,S):
        if dep==depth:
            stats['schedules']+=1;out.add(key(u,c,k));return
        prior=set(S)
        for p in sorted(u.active_pairs()):
            if sleep and p in prior:stats['sleep_skips']+=1;continue
            v=clone(u);i=RULES.index(v.rewrite(*p));stats['native_trials']+=1
            dfs(v,dep+1,inc(c,i),k+defect(u,v),prior.copy() if sleep else set())
            prior.add(p)
    dfs(clone(root),0,(0,0,0),0,set());return out,dict(stats)

def sleep_audit():
    states,_=phase_states();rng=random.Random(165004);rows=[]
    roots=[(f'phase_{i}',clone(states[i])) for i in (9,21,26,41,42)]+[(f'random_{i}',random_root(rng,8)) for i in range(12)]
    for label,P in roots:
        a,s=schedules(P,4);b,t=schedules(P,4,True);assert a==b
        rows.append(dict(label=label,root=P.state(),depth=4,raw=s,reduced=t,unique=len(a)))
    return rows

class Tagged:
    def __init__(self,u,registry):self.u=clone(u);self.tags={a:i for i,a in enumerate(sorted(u.agents))};self.reg=registry
    def event(self,p):return tuple(sorted(self.tags[a] for a in p))
    def step(self,p):
        e=self.event(p);n=self.u.next_id;self.u.rewrite(*p)
        for a in p:del self.tags[a]
        for j,a in enumerate(range(n,self.u.next_id)):
            self.tags[a]=self.reg.setdefault((e,j),1000000+len(self.reg))
        return e
    def step_event(self,e):
        inv={b:a for a,b in self.tags.items()};p=tuple(sorted(inv[x] for x in e));assert p in self.u.active_pairs();assert self.step(p)==e
    def tagged_state(self):
        return (sorted((self.tags[a],sp) for a,sp in self.u.agents.items()),sorted((self.tags[a],i,self.tags[b],j) for (a,i),(b,j) in self.u.wires.items()))

def fair_audit():
    c=load('g162_phase.json')['certificate'];P=clone(c['root']);trace=c['trace'];Q=clone(P)
    for p in trace:Q.rewrite(*p)
    assert mapping(P,Q) and not set(P.agents)&set(Q.agents) and len(components(P))==1
    rng=random.Random(165005);rows=[]
    for trial in range(16):
        reg={};r=Tagged(P,reg);random_events=[];random_trace=[]
        for _ in range(24+24*(trial%3)):
            p=rng.choice(r.u.active_pairs());random_trace.append(p);random_events.append(r.step(p))
        initial_random=clone(r.u);s=Tagged(P,reg);cycle_events=[];periods=0
        while not set(random_events)<=set(cycle_events):
            m=mapping(P,s.u);assert m;old=set(s.u.agents)
            ref=clone(P)
            for p in trace:
                q=tuple(m[a] for a in p);n=s.u.next_id;rn=ref.next_id;cycle_events.append(s.step(q));ref.rewrite(*p)
                for a in p:del m[a]
                m.update(zip(range(rn,ref.next_id),range(n,s.u.next_id)))
            assert mapping(P,s.u) and not old&set(s.u.agents);periods+=1
            assert periods<=10
        residual=[e for e in cycle_events if e not in set(random_events)];assert len(set(cycle_events))==len(cycle_events)
        for e in residual:r.step_event(e)
        assert r.tagged_state()==s.tagged_state() and canon(r.u)==canon(P)
        rows.append(dict(trial=trial,prefix=random_trace,periods=periods,cycle_events=len(cycle_events),residual_events=len(residual),prefix_population=len(initial_random.agents)))
    return dict(root=P.state(),cycle=trace,period_length=len(trace),initial_agents=len(P.agents),turnover=True,rows=rows)

def run():
    z=dict(sleep=sleep_audit(),fair=fair_audit());save('g165_causal.json',z);print([(r['label'],r['raw'].get('schedules',0),r['reduced'].get('schedules',0)) for r in z['sleep']]);print([(r['periods'],r['residual_events']) for r in z['fair']['rows']])
if __name__=='__main__':run()
