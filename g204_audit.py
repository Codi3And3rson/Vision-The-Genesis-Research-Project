"""Independent certificate replay, interface labelling and batch-order controls."""
from g204_research import *

def audit():
    z=read('g204_evidence.json');stats=collections.Counter();groups={};outer={};features=[]
    for r in z['rows']:
        source=Universe.from_state(r['source']);root=r['root'];assert repr(local(source,root,2))==r['motif'];order=order_ball(source,root);p0=r['passive'][0];anchors=p0['anchors'];sig=None
        for p in r['passive']:
            a=Universe.from_state(p['initial']);ref=Universe.from_state(r['source']);rev=Universe.from_state(p['initial']);m=dict(zip(order,range(1,len(order)+1)));bd=p['boundary'];assert [b['anchor'] for b in bd]==p['anchors'];assert all(ref.wires[tuple(b['inside'])]==tuple(b['outside']) for b in bd);assert set(tuple(b['inside']) for b in bd)=={x for x,y in ref.wires.items() if x[0] in order and y[0] not in order};check_projection(a,ref,m,bd);pos=0
            for end in p['rounds']:
                ps=a.active_pairs();assert [list(x) for x in ps]==p['trace'][pos:end]
                for x,y in ps:
                    u,v=p['reference_trace'][pos];i,j=ref.next_id,a.next_id;assert m[u]==x and m[v]==y;assert a.rewrite(x,y)==ref.rewrite(u,v);del m[u];del m[v];m.update(zip(range(i,ref.next_id),range(j,a.next_id)));check_projection(a,ref,m,bd);pos+=1;stats['passive_steps']+=1;stats['source_steps']+=1
                for pair in reversed(rev.active_pairs()):rev.rewrite(*pair);stats['reverse_steps']+=1
                assert projection(a,p['anchors'])==projection(rev,p['anchors']);stats['rounds']+=1
            assert a.state()==p['final'] and ref.state()==p['reference_final'] and not a.active_pairs();s=projection(a,p['anchors']);assert sig is None or sig==s;sig=s;stats['passive_contexts']+=1
        if r['motif'] in groups:assert groups[r['motif']]==sig;stats['same_motif_comparisons']+=1
        else:groups[r['motif']]=sig
        ext=[tuple(b['outside']) for b in p0['boundary']];outer.setdefault(r['motif'],set()).add(tuple((source.agents[a],p,tuple(j for j,(b,q) in enumerate(ext) if a==b)) for a,p in ext))
        a=Universe.from_state(r['active']['initial']);pos=0
        for end in r['active']['rounds']:
            ps=a.active_pairs();assert [list(p) for p in ps]==r['active']['trace'][pos:end]
            for p in ps:a.rewrite(*p);stats['active_steps']+=1;pos+=1
        assert a.state()==r['active']['final'];stats['active_contexts']+=1
        v=Universe.from_state(p0['final']);links=sum(v.wires[(a,1)][0] in anchors for a in anchors)//2
        features.append(dict(root=r['source_root'],motif_root=root,module_size=p0['initial_module'],ports=len(anchors),steps=len(p0['trace']),output_module_size=p0['final_module'],paired_boundary_ports=links,output_components=len(components(v)),active_status=r['active']['status']))
    for r in z['replication']:
        c=r['construction'];u=Universe.from_state(c['initial']);orig=Universe.from_state(c['original']);order=canonical_order(orig)
        for p in c['trace']:u.rewrite(*p);stats['construction_steps']+=1
        assert u.state()==c['machine_final'];assert {frozenset(ids) for ids in c['machines']}=={frozenset(ids) for ids in components(u)};assert all(verify_mapping(orig,component(u,set(ids)),dict(zip(order,ids))) for ids in c['machines']);assert not set(u.agents)&{a for a,_ in c['initial']['agents']}
        ref=next(x['passive'][0] for x in z['rows'] if (x['source_root'],x['root'])==(r['source_root'],r['root']));pos=0
        # Execute the two copies in opposite branch order from the retained experiment.
        v=Universe.from_state(c['machine_final']);out=[]
        for ids in reversed(c['machines']):
            m=dict(zip(order,ids));w=Universe.from_state(ref['initial'])
            for a,b in ref['trace']:
                i,j=w.next_id,v.next_id;assert v.rewrite(m[a],m[b])==w.rewrite(a,b);m.update(zip(range(i,w.next_id),range(j,v.next_id)));stats['reverse_copy_operation_steps']+=1
            live={m[a] for a in w.agents};assert verify_mapping(w,component(v,live),{a:m[a] for a in w.agents});out.extend(live)
        assert set(out)==set(v.agents)
        for p in r['operation_trace']:u.rewrite(*p);stats['copy_operation_steps']+=1
        assert u.state()==r['final'] and canon(u)==canon(v);stats['replication_trials']+=1
    stats['motifs']=len(groups);stats['motifs_with_distinct_outer_alias_patterns']=sum(len(s)>1 for s in outer.values());stats['boundary_pairing_instances']=sum(x['paired_boundary_ports']>0 for x in features);stats['boundary_pairs']=sum(x['paired_boundary_ports'] for x in features)
    out=dict(stats=dict(stats),features=features);dump('g204_audit.json',out);print(json.dumps(out['stats'],indent=2));return out
if __name__=='__main__':audit()
