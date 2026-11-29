"""G153: binary-preserving erasure postponement on the unchanged native kernel.
All state mutations after initialization are native rewrites. The observer maps
allocation identifiers between the original execution and its reordered copy.
"""
import json, collections, random
from pathlib import Path
from genesis_kernel import Universe
from g134_demo import mapped
from g143_guard import clone

def binary(u,a):return u.agents[a]!='epsilon'
def counts(u):return sum(s!='epsilon' for s in u.agents.values()),sum(s=='epsilon' for s in u.agents.values())

def postpone(root, trace, finish=False, detail=False):
    r=clone(root);s=clone(root);mp={a:a for a in r.agents};skipped=[];hist=collections.Counter();E=F=edges=checks=0;peak=len(s.agents);actual_peak=len(r.agents);n0=len(s.agents);e0=counts(s)[1];native_trace=[]
    for pair in trace:
        q=tuple(pair);assert r.wires[q[0],0]==(q[1],0);keep=all(binary(r,a) for a in q);n=r.next_id;rule=r.rewrite(*q);born=list(range(n,r.next_id));hist[rule]+=1
        if keep:
            p=tuple(sorted(mp[a] for a in q));assert s.wires[p[0],0]==(p[1],0);k=s.next_id;assert s.rewrite(*p)==rule;mp.update(zip(born,range(k,s.next_id)));native_trace.append(p)
        else:
            skipped.append((q,rule,born));E+=rule!='epsilon-epsilon';F+=rule=='epsilon-epsilon'
        # Every surviving binary agent and binary-to-binary wire survives in shadow.
        for a,t in r.agents.items():
            if t!='epsilon':assert s.agents[mp[a]]==t
        for (a,i),(b,j) in r.wires.items():
            if a<b and binary(r,a) and binary(r,b):assert s.wires[mp[a],i]==(mp[b],j);edges+=1
        rb,re=counts(r);sb,se=counts(s);assert sb==rb+E and se==e0 and re==e0+E-2*F
        assert len(s.agents)==len(r.agents)+2*F
        checks+=1;peak=max(peak,len(s.agents));actual_peak=max(actual_peak,len(r.agents))
    before=len(s.agents);before_b=counts(s)[0];end_b=counts(r)[0];end_n=len(r.agents);end_ref=r.state()
    if finish:
        for q,rule,born in skipped:
            p=tuple(sorted(mp[a] for a in q));assert s.wires[p[0],0]==(p[1],0);k=s.next_id;assert s.rewrite(*p)==rule;mp.update(zip(born,range(k,s.next_id)));native_trace.append(p);peak=max(peak,len(s.agents))
        assert mapped(r,s,{a:mp[a] for a in r.agents})
    out=dict(initial=n0,initial_epsilon=e0,reference_steps=len(trace),binary_steps=len(trace)-len(skipped),binary_erasures=E,epsilon_annihilations=F,reference_final=end_n,reference_binary=end_b,postponed_final=before,postponed_binary=before_b,reference_peak=actual_peak,postponed_peak=peak,edge_checks=edges,population_checks=checks,completed=finish,final_population=len(s.agents),hist=dict(hist))
    if detail:out.update(trace=native_trace,output=s.state(),reference_output=end_ref)
    return out

def inherited():
    load=lambda f:json.loads(Path(f).read_text())['rows']
    for i,row in enumerate(load('g151_erasure.json')):
        for tag in ('reference','alternate'):yield 'erasure',i,tag,row['capped'],row[tag]['trace']
    for group,f in [('turnover','g151_turnover.json'),('cascade','g152_cascade.json')]:
        for i,row in enumerate(load(f)):
            for j,t in enumerate(row['trials']):yield group,i,str(j),row['root'],t['trace']

def fixture(rng,index):
    # Arbitrary open or closed port matchings, including same-agent wires.
    u=Universe(capacity=4096,fuel=10000);ports=[]
    for i in range(4+index%13):
        a=u.new_agent(rng.choice(('gamma','delta','epsilon')));ports.extend((a,j) for j in range(1 if u.agents[a]=='epsilon' else 3))
    rng.shuffle(ports)
    for a,b in zip(ports[::2],ports[1::2]):
        if rng.random()>.13:u.connect(a,b)
    root=u.state();tr=[]
    for _ in range(48):
        ps=u.active_pairs()
        if not ps or len(u.agents)>100:break
        q=rng.choice(ps);u.rewrite(*q);tr.append(q)
    return root,tr

def main():
    rows=[]
    for g,i,j,r,tr in inherited():
        a=postpone(r,tr,True);a.update(group=g,index=i,trial=j);rows.append(a)
        if len(rows)%100==0:print('inherited',len(rows),flush=True)
    rng=random.Random(153001);fixtures=[]
    for i in range(1024):
        r,tr=fixture(rng,i);a=postpone(r,tr,True);a.update(index=i);fixtures.append(a)
    result=dict(rows=rows,fixtures=fixtures)
    Path('g153_postpone.json').write_text(json.dumps(result,indent=2)+'\n')
    for g,rs in [(g,[r for r in rows if r['group']==g]) for g in ('erasure','turnover','cascade')]+[('fixtures',fixtures)]:
        print(g,len(rs),{k:sum(r[k] for r in rs) for k in ('reference_steps','binary_steps','binary_erasures','epsilon_annihilations','edge_checks','population_checks')},'max peak',max(r['postponed_peak'] for r in rs),flush=True)
if __name__=='__main__':main()
