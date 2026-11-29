"""Focused topology refinement and explicit cleanup postponement counterexamples."""
from g087_extended import *

def postpone(a):
    u=Universe.from_state(a['initial']);steps=[];cleanup=None;skipped=False
    for p in a['examples']['strict']['pairs']:
        if 2 in p:cleanup=(u.next_id,u.next_id+1)
        if p==cleanup:skipped=True;continue
        if X in p:
            assert skipped and p in u.active_pairs() and cleanup in u.active_pairs()
            gs=tuple(range(cleanup[0]+2,cleanup[0]+4));assert all(u.agents[g]=='gamma' and not loop(u,g,'gamma') for g in gs)
            return dict(trace=steps,enabled=p,cleanup=cleanup,children=gs,state=u.state(),carrier=next(g for g in p if g!=X))
        assert p in u.active_pairs();steps.append(native_step(u,p))
    raise AssertionError('no reception')

def seeds():
    out=[]
    for a in gate_contractions():
        u=Universe.from_state(a['initial']);out.append((dict(u.agents),norm((p,q) for p,q in u.wires.items() if p<q),'gate'))
    r=json.loads((ROOT/'g087_extended.json').read_text())
    for row in r['cooperative']['rows']:
        if row['best']==4:out.append(({int(a):k for a,k in row['kinds'].items()},norm(row['edges']),'receipt'))
    return out

def candidates_refined():
    seen=set()
    for k,es,family in seeds():
        allowed=[e for e in es if e[0][0]!=e[1][0] and (1,T)!=tuple(sorted((e[0][0],e[1][0])))]
        for e,f in combinations(allowed,2):
            a,b=e;c,d=f
            for joins in (((a,c),(b,d)),((a,d),(b,c))):
                new=norm([x for x in es if x!=e and x!=f]+list(joins));key=(tuple(sorted(k.items())),new)
                if key in seen or not connected(k,new):continue
                seen.add(key);yield k,new,family

def run():
    rows=[];tot=Counter();progress=Counter();witnesses=[]
    for k,e,f in candidates_refined():
        a=audit(build(k,e),limit=400,stop=True,cooperative=True);c=a['counts'];status='rejected' if c.get('unsafe') or c.get('terminal_reject') else 'inconclusive' if any('bound' in x for x in c) else 'strict'
        row=dict(kinds=k,edges=e,family=f,status=status,counts=c,states=a['states'],best=a['best'],reasons=a['reasons']);rows.append(row);tot[status]+=1;tot['states']+=a['states'];progress[a['best']]+=1
        if status=='strict':witnesses.append(dict(row=row,audit=a));print('SUCCESS',row,flush=True)
    gates=gate_contractions();p=[postpone(a) for a in gates]
    print('refined',len(rows),tot,progress,flush=True)
    print('postponement',[(x['enabled'],x['cleanup'],x['children'],len(x['trace'])) for x in p],flush=True)
    r=dict(summary=dict(tot),progress=dict(progress),rows=rows,witnesses=witnesses,postponements=p)
    (ROOT/'g087_refined.json').write_text(json.dumps(r,separators=(',',':'))+'\n');return r
if __name__=='__main__':run()
