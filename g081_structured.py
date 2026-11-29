from g081_handoff import *
def gen(count=10000):
    rng=random.Random(8102);seen=set()
    while len(seen)<count:
        kinds=('gamma','gamma','gamma',*rng.choices(('gamma','delta'),k=4));ports=[(9,1),(10,0),*((a,p) for a in range(3,9) for p in range(3) if (a,p) not in ((3,0),(4,0)))];rng.shuffle(ports)
        edges=(((2,1),(3,0)),((2,2),(4,0)),*sorted(tuple(sorted((a,b))) for a,b in zip(ports[::2],ports[1::2])))
        if (kinds,edges) in seen:continue
        u,f,_=build(kinds,edges)
        if len(rooted(u,1)[1])!=len(u.agents) or len(u.active_pairs())!=1:continue
        seen.add((kinds,edges));yield kinds,edges,u,f
if __name__=='__main__':
    r=search(gen(3000),limit=200);(ROOT/'g081_search7.json').write_text(json.dumps(r,separators=(',',':'))+'\n');print(r['summary'])
