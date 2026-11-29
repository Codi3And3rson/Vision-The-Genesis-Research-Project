"""Independent GF(2) strand calculation; native kernel only supplies base rewrite geometry."""
import json,random
from g147_cover import *

def edge(a,b):return tuple(sorted((a,b)))

def columns(core):
    v,tr,m=setup(core);ws=wires(v);tags={w:1<<i for i,w in enumerate(ws)};checks=0
    for a,b in tr:
        if v.agents[a]=='delta' and v.agents[b]=='gamma':a,b=b,a
        dead={a,b};bd={(x,i) for x in dead for i in (1,2)};principal=edge((a,0),(b,0));t=tags[principal];n=v.next_id
        # Each path is a list of original wire segments and local splice segments.
        adj={p:[] for p in bd};new={w:d for w,d in tags.items() if not any(x[0] in dead for x in w)}
        def add(x,y,d):adj.setdefault(x,[]).append((y,d));adj.setdefault(y,[]).append((x,d))
        for (x,y),d in tags.items():
            if x in bd or y in bd:add(x,y,d)
        if v.agents[a]!=v.agents[b]:
            for i,p in enumerate(((a,1),(a,2),(b,1),(b,2))):add(p,(n+i,0),t if i>=2 else 0)
            for x,y in (((n,1),(n+2,1)),((n,2),(n+3,1)),((n+1,1),(n+2,2)),((n+1,2),(n+3,2))):new[edge(x,y)]=0
        else:
            for i,j in (((1,2),(2,1)) if v.agents[a]=='gamma' else ((1,1),(2,2))):add((a,i),(b,j),t)
        seen=set()
        for root in adj:
            if root in seen:continue
            stack=[root];comp={root};potential={root:0}
            for x in stack:
                for y,d in adj[x]:
                    if y not in comp:comp.add(y);stack.append(y);potential[y]=potential[x]^d
            seen|=comp;ends=sorted(comp-bd);assert len(ends)<=2
            if len(ends)==2:new[tuple(ends)]=potential[ends[0]]^potential[ends[1]]
        v.rewrite(a,b);assert set(new)==set(wires(v));tags=new;checks+=len(tags)
    start,_,_=setup(core);masks=[tags[edge((m[a],p),(m[b],q))] for (a,p),(b,q) in ws];rawcols=[sum(((x>>i)&1)<<j for j,x in enumerate(masks)) for i in range(len(ws))]
    return [gauge(start,x)[0] for x in rawcols],checks

def main():
    a=json.load(open('g147_cover.json'))['rows'];b=json.load(open('g136_cores.json'))['rows'];out=[]
    for r,c in zip(a,b):
        cols,checks=columns(c['core']);assert cols==r['columns'];base,tr,m=setup(c['core']);rng=random.Random(14733);gchecks=0
        # A gauge change on the input must vanish from the output quotient.
        for node in base.agents:
            g=sum(1<<i for i,((x,p),(y,q)) in enumerate(wires(base)) if (x==node) != (y==node));assert xor_map(cols,g)==0;gchecks+=1
        out.append(dict(id=r['id'],columns=len(cols),strand_wire_checks=checks,gauge_checks=gchecks))
    json.dump(dict(rows=out),open('g147_strands.json','w'),indent=2);print(out)
if __name__=='__main__':main()
