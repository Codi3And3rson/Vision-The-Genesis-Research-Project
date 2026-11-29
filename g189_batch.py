"""Independent bounded batch replay; no changes to the founding kernel."""
from g189_research import *
import sys

def batch(start,end):
    z=read('g189_branches.json');ns=z['nodes'];stats=collections.Counter()
    for n in ns[start:end]:
        u=Universe.from_state(n['initial']);assert key(u)==n['key']
        if n['status']=='node_cap':continue
        for p in n['trace']:u.rewrite(*p);stats['steps']+=1
        assert u.state()==n['final'];cs=components(u)
        if n['status']=='split':
            assert sorted(canon(component(u,c)) for c in cs)==sorted(canon(Universe.from_state(ns[j]['initial'])) for j in n['children']);stats['splits']+=1
        if n['status']=='extinct':assert not u.agents
        if n['status']=='normal':assert u.agents and not u.active_pairs()
        stats['segments']+=1
    return dict(start=start,end=end,stats=dict(stats))
if __name__=='__main__':print(json.dumps(batch(int(sys.argv[1]),int(sys.argv[2]))))
