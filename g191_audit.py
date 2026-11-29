"""Replay split repair controls and check one-step split inversion on a structured sample of
closed connected two-agent output component combinations."""
from g191_research import *

def two_agent_outputs():
    seen={};
    for kinds in product(ARITY,repeat=2):
        ports=[(a,p) for a,s in enumerate(kinds,1) for p in range(ARITY[s]+1)]
        for es in matchings(ports,False):
            v=Universe(capacity=10000,fuel=1000000)
            for s in kinds:v.new_agent(s)
            for a,b in es:v.connect(a,b)
            if len(components(v))==1:seen.setdefault(canon(v),v.state())
    return list(seen.values())

def small_split_audit():
    states=two_agent_outputs();stats=collections.Counter();cache={};sources={}
    pairs=sorted({tuple(sorted((i,j))) for i in range(len(states)) for j in (i,(i+1)%len(states),len(states)-1-i)})
    for i,j in pairs:
        T=join(ready(states[i]),ready(states[j]));inv,st=invert(T,split=True);cache[canon(T)]=set(inv);stats['target_pairs']+=1;stats['inverse_descriptions']+=st['native_verified']
        for k,(s,p,rule) in inv.items():sources.setdefault(k,s)
    for s in sources.values():
        u=ready(s)
        for p in u.active_pairs():
            v=ready(s);rule=v.rewrite(*p);stats['forward_trials']+=1
            cs=components(v)
            if len(cs)!=2 or any(len(ids)!=2 for ids in cs):continue
            assert canon(u) in cache[canon(v)];stats['split_recovered']+=1;stats[rule]+=1
    stats['output_types']=len(states);stats['unique_sources']=len(sources);stats['possible_target_pairs']=len(states)*(len(states)+1)//2;return dict(stats)

def replay(z):
    stats=collections.Counter();ws=read('g064_results.json')['witnesses'];records=[]
    for ref,t in z['extinction_certificates']:
        u=ready(ref)
        for p in t:u.rewrite(*p);stats['waste_steps']+=1
        assert not u.agents;stats['waste_types']+=1
    for r in z['controls']:
        w=ws[r['daughter']];D=ready(w['initial']);v=ready(r['initial']);assert v.rewrite(*r['trace'][0])==r['rule'];cs=components(v);assert len(cs)==2
        base=v.state();offset=1;assigned=[]
        # Independently BFS on each separated branch, compare native bank repair
        # with the shortest branch history. (Bank paths need not be shortest.)
        for ids,n in zip(cs,r['repair']):
            A=component(v,ids);rr=exact_branch(A,D,n,2000);assert rr['trace'] is not None
            assigned.append((A.state(),rr['trace'],ids));stats['independent_branch_trials']+=rr['stats'].get('trials',0)
        for p in r['trace'][1:]:v.rewrite(*p)
        assert v.state()==r['final'];stats['repair_steps']+=len(r['trace'])-1;stats['split_steps']+=1
        alt=ready(base);tt=[]
        for ref,t,ids in assigned[::-1]:lift(alt,ref,ids,t,tt)
        assert canon(alt)==canon(v)==tuple(sorted(canon(D)+canon(D)));stats['reverse_repair_steps']+=len(tt)
        initial=v.state();cont=[];starts=components(v)
        for ids in starts:
            start=set(ids);live=ids
            for _ in range(16):
                _,live=lift(v,w['initial'],live,w['pairs'],cont);assert mapping(D,component(v,live))
            assert not start&set(live)
        assert len(components(v))==2;stats['continuation_steps']+=len(cont);stats['cycles']+=32;stats['controls']+=1
        records.append(dict(initial=initial,trace=cont,final=v.state()))
    return dict(stats=dict(stats),continuations=records,small_split=small_split_audit())
if __name__=='__main__':
    z=replay(read('g191_evidence.json'));open('g191_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(json.dumps({k:v for k,v in z.items() if k!='continuations'},indent=2))
