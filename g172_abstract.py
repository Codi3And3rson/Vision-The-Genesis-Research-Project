"""Independent native local-template audit and unbounded star overapproximation."""
from g172_reach import *

def star(u,a):return (u.agents[a],tuple(port_type(u.agents,u.wires[a,i]) for i in range(3)))

def native_templates():
    def matches(todo,intr=(),ext=()):
        if not todo:yield intr,ext;return
        a,*rest=todo
        yield from matches(rest,intr,ext+(a,))
        for b in rest:yield from matches([x for x in rest if x!=b],intr+((a,b),),ext)
    edge_rules=set();star_rules=set();n=0
    for sp,sq in [('gamma','delta'),('gamma','gamma'),('delta','delta')]:
        for intr,ext in matches(list(range(4))):
            for types in itertools.product(TYPES,repeat=len(ext)):
                u=Universe(capacity=30,fuel=100);a=u.new_agent(sp);b=u.new_agent(sq);u.connect((a,0),(b,0));aux=[(a,1),(a,2),(b,1),(b,2)]
                for i,j in intr:u.connect(aux[i],aux[j])
                exterior=[]
                for i,(s,p) in zip(ext,types):
                    x=(u.new_agent(s),p);u.connect(aux[i],x);exterior.append(x)
                req=frozenset(edge_sig(u.agents,x,y) for x,y in wires(u));sr=frozenset(star(u,x) for x in (a,b));old=[port_type(u.agents,u.wires[x]) for x in exterior];oldids=set(u.agents);u.rewrite(a,b);n+=1
                new=frozenset(edge_sig(u.agents,x,y) for x,y in wires(u));edge_rules.add((req,new));sn=frozenset(star(u,x) for x in set(u.agents)-oldids)
                subst=frozenset((port_type(u.agents,x),y,port_type(u.agents,u.wires[x])) for x,y in zip(exterior,old))
                star_rules.add((sr,sn,subst))
    assert edge_rules==set(templates())
    return n,star_rules

def closure(u,rules):
    stars={star(u,a) for a in u.agents};subs=set();hist=[len(stars)]
    while True:
        new=set(stars)
        for req,born,changes in rules:
            if req<=stars:new.update(born);subs.update(changes)
        for sp,nb in stars:
            for i,t in enumerate(nb):
                for pt,b,c in subs:
                    if pt==(sp,i) and b==t:
                        v=list(nb);v[i]=c;new.add((sp,tuple(v)))
        if new==stars:return stars,hist,len(subs)
        stars=new;hist.append(len(stars))

def run():
    n,rules=native_templates();z=dict(native_templates=n,unique_star_templates=len(rules),repairs=[],audits=[])
    for r in load('g168_repair.json')['rows']:
        R=clone(r['remainder']);P=clone(r['root']);S,h,s=closure(R,rules);bad=sorted({star(P,a) for a in P.agents}-S);z['repairs'].append(dict(label=r['label'],history=h,substitutions=s,excluded=bad));print('star',r['label'],h,len(bad),flush=True)
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);S,h,s=closure(R,rules);H,_=quota_wave(R,tuple(r['q']));u=clone(R)
        for e in H.events:
            u.rewrite(*e['pair']);assert {star(u,a) for a in u.agents}<=S
        z['audits'].append(dict(label=r['label'],history=h,substitutions=s,events=len(H.events)))
    save('g172_abstract.json',z);return z
if __name__=='__main__':run()
