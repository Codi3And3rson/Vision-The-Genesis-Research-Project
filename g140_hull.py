"""Recover the exact convex hull of reachable species populations with support queries."""
import json
from math import gcd
from g135_identity import clone
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g135_certify import instantiate
from g140_fingerprint import template,support,value,weights


def point(u):return (sum(s=='gamma' for s in u.agents.values()),sum(s=='delta' for s in u.agents.values()))
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(points):
    xs=sorted(set(points));a=[];b=[]
    for p in xs:
        while len(a)>=2 and cross(a[-2],a[-1],p)<=0:a.pop()
        a.append(p)
    for p in reversed(xs):
        while len(b)>=2 and cross(b[-2],b[-1],p)<=0:b.pop()
        b.append(p)
    return a[:-1]+b[:-1]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def normal(a,b):
    x,y=b[1]-a[1],a[0]-b[0];g=gcd(x,y);return x//g,y//g

def run():
    rows=[]
    for r in json.load(open('g136_cores.json'))['rows']:
        c=r['core'];ss,tr,ks,*_=template(c);u=ss[0];g=phase_graph(fixed_transducer(u,tr,{int(a):b for a,b in c['mapping'].items()}));cache={};pts=set()
        def ask(d):
            if d not in cache:
                z=support(g,weights(ks,d));v=value(u,d)+z['extra'];q,seq=instantiate(c,z['counts']);p=point(q);assert dot(p,d)==v;cache[d]=dict(direction=d,maximum=v,point=p,certificate=z,sequence=seq);pts.add(p)
            return cache[d]['maximum']
        for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)):ask(d)
        iterations=0
        while True:
            H=hull(pts);assert len(H)>=3;bad=0;iterations+=1
            for a,b in zip(H,H[1:]+H[:1]):
                d=normal(a,b);v=ask(d);assert v>=dot(d,a);bad+=v>dot(d,a)
            if bad==0:break
            assert iterations<100
        H=hull(pts);facets=[]
        for a,b in zip(H,H[1:]+H[:1]):
            d=normal(a,b);v=ask(d);assert v==dot(d,a)==dot(d,b);facets.append(dict(direction=d,maximum=v))
        # Every attained point lies in every final certified half-plane.
        assert all(dot(f['direction'],p)<=f['maximum'] for p in pts for f in facets)
        rows.append(dict(parent=r['id'],vertices=H,facets=facets,iterations=iterations,queries=list(cache.values())));print(r['id'],H,'queries',len(cache),flush=True)
    return dict(rows=rows,distinct_hulls=len({tuple(r['vertices']) for r in rows}))
if __name__=='__main__':json.dump(run(),open('g140_hull.json','w'),indent=2)
