"""Constructive boundary algebra tests with one and two interacting splices."""
from g109_boundary import *
from genesis_kernel import Universe
from g106_macro import write

def tree(u,k,kind):
    root=u.new_agent(kind);leaf=[(root,1),(root,2)]
    for _ in range(k-1):
        a=u.new_agent(kind);u.connect(leaf.pop(),(a,0));leaf.extend([(a,1),(a,2)])
    return (root,0),leaf

def single(g,d):
    u=Universe(capacity=8192,fuel=1000000);a=u.new_agent('gamma');b=u.new_agent('gamma');u.connect((a,0),(b,0));x,_=tree(u,g,'gamma');y,_=tree(u,d,'delta');u.connect(x,(a,1));u.connect(y,(b,2));return u,(a,b)

def double(g,d,h,e,bridges):
    u=Universe(capacity=8192,fuel=1000000);a=u.new_agent('gamma');b=u.new_agent('gamma');u.connect((a,0),(b,0));x,_=tree(u,g,'gamma');y,L=tree(u,d,'delta');z,R=tree(u,h,'gamma');t,_=tree(u,e,'delta');u.connect(x,(a,1));u.connect(y,(b,2));u.connect(z,(a,2));u.connect(t,(b,1))
    for p,q in zip(L[:bridges],R[:bridges]):u.connect(p,q)
    return u,(a,b)

def run():
    rows=[]
    for g,d in [(1,1),(1,2),(2,2),(3,5),(8,8),(16,16),(32,32),(64,64),(128,128),(512,512)]:
        u,p=single(g,d);r=verify(u,p,execute=g*d<=256);assert r['cost']==g*d and not mixed_cycle(clone(r['terminal']));rows.append(dict(kind='single',params=[g,d],cost=r['cost'],peak=len(u.agents)+r['delta_population'],executed=g*d<=256))
    for g,d,h,e in [(1,1,1,1),(2,3,4,5),(3,4,5,6),(8,8,8,8),(16,16,16,16),(64,64,64,64)]:
        for b in sorted({0,1,min(d,h)+1}):
            u,p=double(g,d,h,e,b);formula=two_wire_formula(u,p);expected=g*d+h*e+g*b*e;r=verify(u,p,execute=expected<=256);assert formula['cost']==r['cost']==expected and formula['cross']==g*b*e
            rows.append(dict(kind='double',params=[g,d,h,e,b],cost=expected,cross=formula['cross'],independent=g*d+h*e,peak=len(u.agents)+r['delta_population'],executed=expected<=256,initial=u.state() if expected<=256 else None))
    return rows
if __name__=='__main__':
    r=run();write('g109_scaling.json',r);print(len(r),sum(x['executed'] for x in r),max(x['cost'] for x in r))
