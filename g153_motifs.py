"""Renewal of six-agent native annihilation motifs inside certified binary recurrence.
A motif consists of one active annihilation and two pairs of currently inactive
principal endpoints. Its native splice activates the two downstream pairs.
No relays are inserted; the motifs are acquired from the existing graph.
"""
import json,collections,random,itertools
from pathlib import Path
from g143_guard import clone
from g134_demo import mapped
from g135_identity import State,prepared
from g135_mutants import correspondence

def motifs(u):
    out=[]
    for a,b in u.active_pairs():
        if u.agents[a]!=u.agents[b] or u.agents[a]=='epsilon':continue
        sp=u.agents[a];rel=[]
        for p,q in ((1,1),(2,2)) if sp=='delta' else ((1,2),(2,1)):
            x=u.wires.get((a,p));y=u.wires.get((b,q))
            if x and y and x[1]==y[1]==0 and x[0]!=y[0] and u.agents[x[0]]==u.agents[y[0]] and u.agents[x[0]]!='epsilon':rel.append(tuple(sorted((x[0],y[0]))))
        if len(rel)==2 and len(set((a,b)+rel[0]+rel[1]))==6:out.append(((a,b),tuple(rel)))
    return out

def eligible(u):
    ms=motifs(u);ds=[m for m in ms if all(u.agents[a]=='delta' for p in (m[0],*m[1]) for a in p)]
    return ms,ds

def build(row,seed,prefer_delta=False):
    w=row['witness'];T=len(w['trace']);base=clone(w['initial']);ev,lookup=prepared(dict(witness=w,initial_population=len(base.agents)),32);deaths={t:e for e,ps in ev.items() for t in ps};assert len(deaths)==2*len(ev);x=State(base);rng=random.Random(seed);prefix=[];sel=None;counts=collections.Counter()
    # Prefer a two-tap all-delta geometry if observed; otherwise any two disjoint
    # six-agent motifs, then a single motif. Present-only selection.
    candidates=[]
    for j in range(96):
        ms,ds=eligible(x.u);counts['frontiers']+=1;counts['motifs']+=len(ms);counts['delta_motifs']+=len(ds);counts['eligible']+=bool(ms);counts['double_delta']+=len(ds)>=2
        if ms:
            chosen=ds[:2] if len(ds)>=2 or (prefer_delta and ds) else ms[:2];score=4 if len(ds)>=2 else 3 if prefer_delta and ds else 2 if len(chosen)>=2 else 1
            if sel is None or score>sel[0]:sel=(score,j,list(prefix),clone(x.u),chosen)
        ps=x.active();p=rng.choice(list(ps));e=lookup[p];x.step(ps[p],e);prefix.append(e)
    if sel is None:return dict(group=row['group'],id=row['id'],counts=dict(counts),status='no_motif')
    score,j,prefix,st,ms=sel;x=State(base)
    for e in prefix:x.step(x.active()[frozenset(ev[e])],e)
    assert mapped(st,x.u,{a:a for a in st.agents});pairs=[q for m in ms for q in (m[0],*m[1])];ids={a for q in pairs for a in q};assert len(ids)==2*len(pairs)
    # Choose a return long enough for every original motif agent to be consumed.
    K=max([e[0] for e in prefix]+[deaths[x.token[a]][0] for a in ids])+1;assert K+max([0]+[e[0] for e in prefix])<32
    trace=[];rules=[];peak=len(x.u.agents)
    def execute(e):
        nonlocal peak
        q=x.active()[frozenset(ev[e])];trace.append(q);rules.append(tuple(x.u.agents[a] for a in q));x.step(q,e);peak=max(peak,len(x.u.agents))
    # Trigger the native motifs before doing other events. No added relay agents.
    for m in ms:
        a,rs=m;assert all(q not in x.u.active_pairs() for q in rs);execute(lookup[x.pair(a)]);assert all(q in x.u.active_pairs() for q in rs)
        for q in rs:execute(lookup[x.pair(q)])
    for e in ev:
        if e[0]>=K:break
        if e not in x.done:execute(e)
    for k,l in prefix:execute((k+K,l))
    assert len(trace)==K*T and not ids&set(x.u.agents);mp=correspondence(st,x.u);assert mapped(st,x.u,mp)
    # All selected motif agents must now be newly allocated and form the same ports.
    newpairs=[tuple(sorted(mp[a] for a in q)) for q in pairs];assert not ids&{a for q in newpairs for a in q}
    return dict(group=row['group'],id=row['id'],counts=dict(counts),status='renewed',selection=score,frontier=j,base_period=T,periods=K,base_witness=w,base_prefix=prefix,initial=st.state(),trace=trace,mapping=mp,motifs=ms,selected_agents=len(ids),peak=peak,first_six_or_three=rules[:len(pairs)],renewed_pairs=newpairs,final=x.u.state())

def replay(row,cycles=3):
    u=clone(row['initial']);root=clone(u);t=clone(u);m={int(a):b for a,b in row['mapping'].items()};born=[]
    for q in row['trace']:
        n=t.next_id;t.rewrite(*q);born.append(list(range(n,t.next_id)))
    assert mapped(root,t,m)
    ids={a:a for a in root.agents};peak=len(u.agents);checks=0;turnover=0;selected={a for x in row['motifs'] for q in (x[0],*x[1]) for a in q}
    for k in range(cycles):
        prev={ids[a] for a in selected};actual=[tuple(sorted(ids[a] for a in q)) for x in row['motifs'] for q in (x[0],*x[1])];assert all(actual[i] in u.active_pairs() for i in range(0,len(actual),3))
        for j,q in enumerate(row['trace']):
            p=tuple(sorted(ids[a] for a in q));n=u.next_id;rule=u.rewrite(*p);ids.update(zip(born[j],range(n,u.next_id)));peak=max(peak,len(u.agents));checks+=1
            if j<len(actual) and j%3==0:assert all(q in u.active_pairs() for q in actual[j+1:j+3])
        ids={a:ids[b] for a,b in m.items()};assert mapped(root,u,ids);assert not prev&set(u.agents);turnover+=len(prev)
    return dict(cycles=cycles,steps=checks,peak=peak,selected_agent_turnovers=turnover)

def main():
    rows=[];s=collections.Counter();rr=json.loads(Path('g150_compartment.json').read_text())['rows']
    for i,r in enumerate(rr):
        if r['gain']:continue
        z=build(r,153200+i);s.update(z['counts']);rows.append(z)
        if z['status']=='renewed':z['replay']=replay(z)
        print(z['group'],z['id'],z['status'],z.get('selection'),z.get('selected_agents'),z.get('periods'),flush=True)
    i,r=next((i,r) for i,r in enumerate(rr) if r['group']=='g147' and r['id']=='8');a=build(r,153200+i,True);assert a['selection']==3;a['replay']=replay(a,8);assert all(t=='delta' for p in a['first_six_or_three'] for t in p)
    Path('g153_motifs.json').write_text(json.dumps(dict(rows=rows,counts=dict(s),all_delta=a),indent=2)+'\n');print('TOTAL',s,collections.Counter(r.get('selection') for r in rows),'steps',sum(r.get('replay',{}).get('steps',0) for r in rows),flush=True)
if __name__=='__main__':main()
