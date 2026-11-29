"""Independent boundary synthesis; no fixed G074 native birth assignments."""
from collections import Counter
from itertools import combinations_with_replacement, combinations
from pathlib import Path
import json
from genesis_kernel import Universe, ARITY
from g064_recurrence import matchings, rooted, native_step, verify_mapping
from g066_exchange import loop, induced
from g076_boundary import audit as parent_audit
ROOT=Path(__file__).resolve().parent
FIXED=(((1,1),(1,2)),((2,1),(2,2)),((1,0),(3,0)),((8,1),(9,1)),((8,2),(10,1)))
def world(kinds,edges):
    u=Universe(capacity=24,fuel=18)
    for k in ('gamma','gamma','delta',*kinds,'delta','delta','gamma','delta','delta'):u.new_agent(k)
    for a,b in (*FIXED,*edges):u.connect(a,b)
    return u

def candidates():
    boundary={(6,1),(7,1),(8,0)}
    for kinds in combinations_with_replacement(('gamma','delta','epsilon'),2):
        ports=[(2,0),(3,1),(3,2),*((a,p) for a,k in zip((4,5),kinds) for p in range(ARITY[k]+1)),*sorted(boundary)]
        for nf in (0,2):
            for free in combinations([p for p in ports if p not in boundary],nf):
                for edges in matchings([p for p in ports if p not in free],False):
                    if any(a in boundary and b in boundary for a,b in edges):continue
                    if any((2,0) in e and any(p in boundary for p in e) for e in edges):continue
                    if any((8,0) in e and any(p!=(8,0) and p[1]==0 for p in e) for e in edges):continue
                    if kinds[0]==kinds[1]:
                        def swap(p):return (9-p[0],p[1]) if p[0] in (4,5) else p
                        k=tuple(sorted(tuple(sorted(e)) for e in edges));s=tuple(sorted(tuple(sorted(map(swap,e))) for e in edges))
                        if k>s:continue
                    u=world(kinds,edges)
                    if len(rooted(u,1)[1])!=len(u.agents):continue
                    yield kinds,nf,edges,u

def ready(u,m,birth_floor=11):
    p=u.wires.get((m,1));return p[0] if p and p[1]==0 and loop(u,p[0]) and p[0]>=birth_floor else None

def clone(u):return Universe(capacity=u.capacity,fuel=u.fuel,agents=u.agents.copy(),wires=u.wires.copy(),next_id=u.next_id,tick=u.tick)

def audit(u,limit=3000,cut=None,literal=False):
    u=clone(u)
    if cut is not None:
        a,b=map(tuple,u.state()['wires'][cut]);del u.wires[a];del u.wires[b];u.validate()
    initial=u.state();birth_floor=u.next_id;memo={};visits=0;examples={};peak=len(u.agents);steps=set();reasons=Counter()
    def visit(v,received,trace,early):
        nonlocal visits,peak
        key=(tuple(sorted(v.agents.items())),tuple(sorted(v.wires.items())),v.next_id,v.tick,v.fuel,received,early)
        if not literal and key in memo:return memo[key]
        if visits>=limit:return Counter(node_bound=1)
        visits+=1;peak=max(peak,len(v.agents));pairs=v.active_pairs();roles=[ready(v,m,birth_floor) for m in (6,7)]
        early=early or (any(2 in p for p in pairs) and not roles[0])
        hit=next((p for p in pairs if 8 in p),None);error=None
        if hit:
            carrier=next(a for a in hit if a!=8)
            if not (all(roles) and len(set(roles+[carrier]))==3 and carrier>=birth_floor and loop(v,carrier) and not {1,2}&v.agents.keys()):error='receiver_before_both_roles_and_carrier_ready'
            elif set(v.agents)!={6,7,8,9,10,*roles,carrier}:error='receiver_before_packet_cleanup'
        if received and (not all(roles) or v.wires.get((9,1))!=(10,1)):error='lost_role_or_receipt'
        if error:
            reasons[error]+=1;out=Counter(unsafe_prefix=1);examples.setdefault('unsafe_prefix',dict(pairs=trace,state=v.state(),reason=error,enabled=pairs))
        elif not pairs:
            steps.add(v.tick)
            good=received and all(roles) and set(v.agents)=={6,7,9,10,*roles} and v.wires.get((9,1))==(10,1) and all(v.agents.get(m)=='delta' and all((m,p) not in v.wires for p in (0,2)) for m in (6,7,9,10))
            label=('strict_parallel' if early else 'strict_serial') if good else 'terminal_reject';out=Counter({label:1});examples.setdefault(label,dict(pairs=trace,state=v.state(),roles=roles))
        elif not v.fuel:out=Counter(fuel_bound=1)
        else:
            out=Counter()
            for p in pairs:
                if {v.agents[a] for a in p}=={'gamma','delta'} and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=clone(v);w.rewrite(*p);out.update(visit(w,received or 8 in p,trace+[p],early))
        if not literal:memo[key]=out
        return out
    counts=visit(u,False,[],False)
    return dict(counts=dict(counts),states=visits,peak=peak,steps=sorted(steps),reasons=dict(reasons),examples=examples,initial=initial)

def experiment():
    summaries={};witnesses=[];rows=[]
    for kinds,nf,edges,u in candidates():
        label='/'.join(kinds)+f'/free{nf}';c=summaries.setdefault(label,Counter());c['candidates']+=1
        a=audit(u);c.update(a['counts']);c['states']+=a['states'];strict=a['counts'].get('strict_serial',0)+a['counts'].get('strict_parallel',0)
        row=dict(kinds=kinds,free=nf,edges=edges,counts=a['counts'],states=a['states']);rows.append(row)
        if strict:
            witnesses.append(dict(**row,audit=a));c['any_strict']+=1
            if strict==sum(a['counts'].values()):c['all_strict']+=1;print('POSITIVE',label,edges,a['counts'],flush=True)
        if len(rows)%5000==0:print('progress',len(rows),flush=True)
    d=dict(summaries=summaries,rows=rows,witnesses=witnesses)
    (ROOT/'g077_search.json').write_text(json.dumps(d,separators=(',',':'))+'\n');print('summaries',summaries,flush=True);return d

# Broader family: initial tree with two loop roles, three full-arity packet
# agents and three boundary leaves. Core need not be initially active.
from itertools import permutations

def tree_candidates():
    leaves=(1,2,6,7,8);packet=(3,4,5)
    for kinds in combinations_with_replacement(('gamma','delta'),3):
        seen=set()
        for center in packet:
            l,r=sorted(set(packet)-{center})
            for mid in leaves:
                remaining=tuple(x for x in leaves if x!=mid)
                for left in combinations(remaining,2):
                    right=tuple(x for x in remaining if x not in left)
                    adj={center:(l,r,mid),l:(center,*left),r:(center,*right)}
                    for p3 in permutations(range(3)):
                        for p4 in permutations(range(3)):
                            for p5 in permutations(range(3)):
                                ports={(a,b):p for a,ps in zip(packet,(p3,p4,p5)) for b,p in zip(adj[a],ps)}
                                edges=[]
                                for a in packet:
                                    for b in adj[a]:
                                        if b in packet and b<a:continue
                                        edges.append(((a,ports[a,b]),(b,ports[b,a] if b in packet else (1 if b in (6,7) else 0))))
                                if any((8,0) in e and any(p!=(8,0) and p[1]==0 for p in e) for e in edges):continue
                                # Symmetry quotient only for indistinguishable packet symbols.
                                perms=[p for p in permutations(packet) if all(kinds[a-3]==kinds[b-3] for a,b in zip(packet,p))]
                                def code(perm):
                                    m=dict(zip(packet,perm));return tuple(sorted(tuple(sorted((m.get(a,a),p) for a,p in e)) for e in edges))
                                key=min(code(p) for p in perms)
                                if key in seen:continue
                                seen.add(key)
                                u=Universe(capacity=24,fuel=18)
                                for k in ('gamma','gamma',*kinds,'delta','delta','gamma','delta','delta'):u.new_agent(k)
                                for a,b in (*FIXED[:2],*FIXED[3:],*key):u.connect(a,b)
                                yield kinds,key,u

def tree_experiment():
    summaries={};rows=[];witnesses=[];best=None
    for kinds,edges,u in tree_candidates():
        c=summaries.setdefault('/'.join(kinds),Counter());c['candidates']+=1
        a=audit(u);c.update(a['counts']);c['states']+=a['states'];strict=a['counts'].get('strict_serial',0)+a['counts'].get('strict_parallel',0)
        row=dict(kinds=kinds,edges=edges,initial_active=u.active_pairs(),counts=a['counts'],states=a['states']);rows.append(row)
        if strict:
            c['any_strict']+=1;witnesses.append(row)
            if strict==sum(a['counts'].values()):
                c['all_strict']+=1
                if best is None:best=dict(row=row,audit=a)
                print('POSITIVE TREE',row,flush=True)
    d=dict(summaries=summaries,rows=rows,witnesses=witnesses,best=best)
    (ROOT/'g077_tree.json').write_text(json.dumps(d,separators=(',',':'))+'\n');print('tree',summaries,flush=True);return d

def from_tree(row):
    u=Universe(capacity=24,fuel=18)
    for k in ('gamma','gamma',*row['kinds'],'delta','delta','gamma','delta','delta'):u.new_agent(k)
    for a,b in (*FIXED[:2],*FIXED[3:],*row['edges']):u.connect(tuple(a),tuple(b))
    return u

def calibration():
    # G074 local prefix, independent passive role anchors, explicit gamma receiver.
    u=Universe(capacity=24,fuel=18)
    for k in ('gamma','gamma','delta','gamma','delta','delta','delta','gamma','delta','delta','delta','gamma'):u.new_agent(k)
    edges=(*FIXED,((3,1),(4,0)),((4,1),(2,0)),((4,2),(5,0)),((3,2),(6,1)),((5,1),(7,1)),((5,2),(11,0)),((11,1),(12,0)),((11,2),(12,1)),((12,2),(8,0)))
    for a,b in edges:u.connect(a,b)
    return u

def replay(initial,pairs):
    u=Universe.from_state(initial);trace=[]
    for p in pairs:
        assert tuple(p) in u.active_pairs();trace.append(native_step(u,tuple(p)))
    return dict(trace=trace,final=u.state())

def evidence():
    d=json.loads((ROOT/'g077_tree.json').read_text());witness=d['witnesses'][0];a=audit(from_tree(witness),literal=True)
    # Explicit receiver/role topology at the safe enabling state and at unsafe state.
    for label,e in a['examples'].items():
        e['replay']=replay(a['initial'],e['pairs'])
        assert e['replay']['final']==e['state']
    cal=calibration();c=audit(cal);literal=audit(cal,literal=True)
    cuts=[dict(cut=i,**audit(cal,cut=i)) for i in range(len(cal.state()['wires']))]
    parent=[parent_audit(n) for n in (1,2,4,8,16)]
    target=induced(cal,[1,2]);e=c['examples']['strict_serial'];end=Universe.from_state(e['state']);assert verify_mapping(target,induced(end,e['roles']),dict(zip((1,2),e['roles'])))
    result=dict(calibration=c,literal_calibration=literal['counts'],calibration_cuts=cuts,selected_mixed=witness,selected_audit=a,baseline=parent)
    (ROOT/'g077_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('calibration',c['counts'],c['states'],c['steps'],c['peak']);print('cuts',len(cuts),sum((Counter(x['counts']) for x in cuts),Counter()));print('mixed',a['counts'],a['steps']);print('baseline',[(x['n'],x['counts'],x['states']) for x in parent]);return result
if __name__=='__main__':
    experiment();tree_experiment();evidence()
