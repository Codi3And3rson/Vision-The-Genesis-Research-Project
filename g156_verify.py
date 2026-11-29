"""Independent native controls, partial matching soundness, and exhaustive
small-template cross-check. No changes to the kernel or inherited files."""
from g156_skeleton import *
from g064_recurrence import canon,matchings
from g156_closure import mandatory,allocation,check
from g156_small import random_specs

def extract(w):
    u=clone(w['initial']);v=clone(u);trace=[tuple(p) for p in w['trace']];m={int(a):b for a,b in w['mapping'].items()};order=[];born={};orig_events=[]
    for t,p in enumerate(trace):
        # Preserve native consumption order for same species; mixed gamma first.
        a,b=p;sp=v.agents[a];s2=v.agents[b];kind='M' if sp!=s2 else sp[0].upper()
        if kind=='M' and sp=='delta':p=(b,a)
        n=v.next_id;v.rewrite(*p);new=list(range(n,v.next_id));order.append(kind);orig_events.append((p,new));born.update({x:(t,j) for j,x in enumerate(new)})
    assert verify_mapping(u,v,m);assign={'gamma':[],'delta':[]};delays={};maxwrap=0
    for t,(p,new) in enumerate(orig_events):
        for a in p:
            x=a;wrap=0
            while x not in born:
                assert x in m and wrap<=len(m);x=m[x];wrap+=1
            s=born[x];sp=typ(s);assign[sp].append(s);extra=wrap-int(t<=s[0]);assert extra>=0;delays[s]=extra;maxwrap=max(maxwrap,wrap)
    st,ev,mp,out=build(order,assign,delays);assert not out
    gen_to_native={}
    for (p,ids),(q,old) in zip(ev,orig_events):
        for a,b in zip(p+tuple(ids),q+tuple(old)):
            assert gen_to_native.get(a,b)==b;gen_to_native[a]=b
    # Agents resident over more than one period may not be consumed this
    # period; transport their IDs backwards through the boundary bijection.
    mi={b:a for a,b in m.items()}
    while any(a not in gen_to_native for a in mp):
        old=len(gen_to_native)
        for a,b in mp.items():
            if b in gen_to_native:gen_to_native[a]=mi[gen_to_native[b]]
            elif a in gen_to_native:gen_to_native[b]=m[gen_to_native[a]]
        assert len(gen_to_native)>old
    inv={b:a for a,b in gen_to_native.items()};assert len(inv)==len(gen_to_native)
    root=Universe(capacity=8192,fuel=1000000,agents=st[0].copy(),next_id=max(st[0])+1)
    for a,b in wires(u):root.connect((inv[a[0]],a[1]),(inv[b[0]],b[1]))
    assert verify_mapping(root,u,{a:gen_to_native[a] for a in root.agents})
    assert all(gen_to_native[mp[a]]==m[gen_to_native[a]] for a in mp)
    return root,st,ev,mp,maxwrap

def partial_audit(u,p,ids,rng):
    v=clone(u);n=v.next_id;v.rewrite(*p);assert list(range(n,v.next_id))==ids
    assert transfer(u.wires,u.agents,p,ids)==v.wires
    # Compare independent full native execution with arbitrary subsets of known
    # wires; every forced output must be a subset of the actual output.
    opts=wires(u);count=0
    for j in range(3):
        chosen=[(a,b) for a,b in opts if rng.random()<(j+1)/4];partial={a:b for a,b in chosen};partial.update({b:a for a,b in chosen});out=transfer(partial,u.agents,p,ids)
        assert all(v.wires.get(a)==b for a,b in out.items());count+=len(out)//2
    return v,count

def run():
    rng=random.Random(156011);stats=collections.Counter();rows=[]
    for r in load('g155_reconverge.json')['rows']:
        root,st,ev,m,wrap=extract(r['witness']);stats['reference_skeletons']+=1;stats['max_lineage_wrap']=max(stats['max_lineage_wrap'],wrap)
        v=clone(root)
        for p,ids in ev:
            v,n=partial_audit(v,p,ids,rng);stats['full_native_comparisons']+=1;stats['partial_native_comparisons']+=3;stats['forced_partial_wire_checks']+=n
        assert verify_mapping(root,v,m)
        z=solve(st,ev,m,{},None);assert z['status'] in ('partial_fixed_point','native_witness','disconnected_witness'),z
        if z['status']=='partial_fixed_point':
            for a,b in z['known']:assert root.wires[tuple(a)]==tuple(b)
        else:
            q=clone(z['initial']);assert q.wires==root.wires
        stats['control_'+z['status']]+=1;stats['control_iterations']+=z['stats']['iterations'];stats['control_strand_steps']+=z['stats']['strand_steps'];closed=len(root.wires)==3*len(root.agents)
        if closed:
            zz=solve(st,ev,m,{},None,pin=root);assert zz['status']=='native_witness',zz;stats['pinned_closed_controls']+=1
        rows.append(dict(group=r['group'],id=r['id'],closed=closed,initial_population=len(root.agents),period=len(ev),maxwrap=wrap,status=z['status'],known_ports=z['stats'].get('known_parent_ports'),iterations=z['stats']['iterations']))
    # All-born fission controls exercise outgoing strands, although they do not
    # restore a parent; full and partial transport must agree with actual rules.
    for r in load('g155_birth.json')['rows']:
        u=clone(r['root'])
        for p in r['trace']:
            p=tuple(p);ids=list(range(u.next_id,u.next_id+4)) if u.agents[p[0]]!=u.agents[p[1]] else [];u,n=partial_audit(u,p,ids,rng);stats['fission_native_comparisons']+=1;stats['fission_partial_comparisons']+=3;stats['forced_partial_wire_checks']+=n
        assert u.state()==r['final'];assert len(components(u))==2
    # Exhaustive 3-event family: independent cross-closure exclusion or known
    # wrong principal. Repeat with one extra period residence for each
    # non-output slot (one at a time), and all slots delayed together.
    small=collections.Counter();examples={}
    for s in random_specs():
        if s['group']!='exhaustive_M2':break
        a=s['assign'];out=set(s['out']);slots=list(a['gamma'])+list(a['delta']);small['base_skeletons']+=1
        for delays in [{s:1} for s in slots]+[{s:1 for s in slots}]:
            st,ev,m,o=build(s['order'],a,delays);z=solve(st,ev,m,{j:v for j,v in enumerate(o.values())},None);small[z['status']]+=1;small['delay_variants']+=1;small['strand_steps']+=z['stats']['strand_steps'];examples.setdefault(z['status'],dict(spec=s,delays=[[list(s),n] for s,n in delays.items()],result=z))
    # Independently check all retained specific-daughter templates with native
    # monotone iteration using an alternate port-path walker (below).
    from g156_alt import alt_solve
    z=load('g156_skeleton.json');cores={r['id']:clone(r['min_state']) for r in load('g136_cores.json')['rows']}
    for r in z['rows']:
        sp=r['spec'];a={k:list(map(tuple,v)) for k,v in sp['assign'].items()};st,ev,m,o=build(sp['order'],a);dm={int(x):o[tuple(s)] for x,s in sp['daughter_slots'].items()};q=alt_solve(st,ev,m,dm,cores[r['parent']]);expected=r['result']['status'];assert q==expected or {q,expected}<={'contradiction_daughter','contradiction_cross'},(q,r['result']);stats['independent_skeleton_rechecks']+=1;stats['output_order_classification_differences']+=q!=expected
    return dict(stats=dict(stats),controls=rows,delay_variants=dict(small),delay_examples=examples)
if __name__=='__main__':
    z=run();dump('g156_verify.json',z);print(z['stats']);print(z['delay_variants'])
