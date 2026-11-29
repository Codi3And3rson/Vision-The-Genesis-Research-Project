"""Construct target first by preserving an actual native commutation grid,
mutate its external wiring at initialization, then inverse-contract it.
No graph edits during any forward experiment. The predecessor and target
are both checked, with growth or termination certified from the target.
"""
from g101_invariant import *
from g099_mutual import classify
from g096_closure import audit as closure
from g098_validation import audit_phase

def candidates(n=48):
    rng=random.Random(101033);seen={canon(Universe.from_state(s)) for g,s in targets()};entries=json.load(open('g094_general.json'))['cycle_entries'];rng.shuffle(entries)
    total=0
    for e in entries:
        u=fresh(e['entry']);p=next((p for p in u.active_pairs() if {u.agents[x] for x in p}=={'gamma','delta'}),None)
        # Native first mixed commutation from the inherited recurrence.
        if p is None:continue
        b=u.next_id;u.rewrite(*p);grid=set(range(b,b+4));es=[(x,y) for x,y in edges(u) if not(x[0] in grid and y[0] in grid and x[1] and y[1])]
        opts=[]
        for x,y in es:opts.append(('cut',[(x,y)],[]))
        for e1,e2 in combinations(es,2):
            a,b=e1;c,d=e2
            opts.extend([('swap',[e1,e2],[(a,c),(b,d)]),('swap',[e1,e2],[(a,d),(b,c)])])
        rng.shuffle(opts);found=0
        for typ,removed,added in opts:
            v=fresh(u.state())
            for a,b in removed:del v.wires[a];del v.wires[b]
            for a,b in added:v.connect(a,b)
            v.validate();k=canon(v)
            if k in seen or len(rooted(v,min(v.agents))[1])!=len(v.agents) or not v.active_pairs():continue
            inv=list(inverse_comm(v))
            if not inv:continue
            w,p=inv[0];w.capacity=256;w.fuel=1000000
            if len(rooted(w,min(w.agents))[1])!=len(w.agents):continue
            z=fork(w);assert z.rewrite(*p)=='gamma-delta' and canon(z)==k and freeports(z)==freeports(w)
            if canon(w) in seen:continue
            seen.add(k);seen.add(canon(w));total+=1;found+=1
            yield dict(target=v.state(),predecessor=w.state(),pair=p,mutation=typ,removed=removed,added=added,source=e['entry'])
            if total>=n:return
            if found>=4:break

def run(lo,hi):
    rows=[];c=Counter()
    for i,r in enumerate(candidates()):
        if not lo<=i<hi:continue
        x=exact_join(r['predecessor'],forward_depth=15,bound=24,limit=100);t=fresh(r['target']);cl=classify(t.state(),cap=64,steps=160,phases=32)
        row=dict(index=i,**r,search=x,classification=cl)
        if x['returns']:row['closure']=closure(r['predecessor'],bound=32,limit=1500,trace=True)
        rows.append(row);c[cl['status']]+=1;c['return_candidates']+=bool(x['returns']);print(i,r['mutation'],cl['status'],[z['length'] for z in x['returns']],row.get('closure',{}).get('status'),flush=True)
    json.dump(rows,open(f'g101_mutations_{lo}_{hi}.json','w'),separators=(',',':'));print(c)
if __name__=='__main__':
    import sys
    run(int(sys.argv[1]),int(sys.argv[2]))
