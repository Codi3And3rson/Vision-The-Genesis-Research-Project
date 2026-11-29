"""Independent native trace audit of G-186. No live graph edits."""
from g186_transducer import *

def replay(row):
    u=Universe.from_state(row['initial']);P=Universe.from_state(row['initial']);G=Universe.from_state(row['payload']);J=Universe.from_state(row['job_reference']);gr=row['payload_root'];k=2**row['depth'];n=sum(s=='gamma' for s in G.agents.values());e=sum(s=='epsilon' for s in G.agents.values());f=sum(a[1]>0 and b[1]>0 for a,b in G.wires.items() if a<b);assert e==n+1-2*f
    total=0;parent=set(u.agents);counts=collections.Counter()
    for c in row['cycles']:
        assert c['start']==total;old=set(parent);live=None
        for i in range(c['start'],c['end']):
            p=row['trace'][i]
            if live is not None:assert set(p)<=live
            at=u.next_id;counts[u.rewrite(*p)]+=1;total+=1
            if live is not None:live.difference_update(p);live.update(range(at,u.next_id))
            assert not free(u)
            if total==c['emission_end']:
                parent=set(c['parent']);live=set(c['job']);assert set(u.agents)==parent|live and not parent&live and not old&set(u.agents)
                assert len(components(u))==2 and mapping(P,component(u,parent)) and mapping(J,component(u,live));assert total-c['start']==1+n+e+f+2*k-1
                retained=component(u,parent).state();retained['fuel']=0;retained['tick']=0;retained['next_id']=0
            if total==c['copy_end']:
                assert total-c['emission_end']==(k-1)*(n+e+f);assert len(c['copies'])==k;seen=set()
                for ids,leaf in zip(c['copies'],c['leaves']):
                    ids=set(ids);assert not seen&ids and u.agents[leaf]=='epsilon';a,p=u.wires[(leaf,0)];assert p==0 and a in ids
                    assert rooted(component(u,ids),a)[0]==rooted(G,gr)[0];assert set(rooted(u,leaf)[1])==ids|{leaf};seen|=ids|{leaf}
                assert seen==live
        assert total-c['copy_end']==k*(2*n+1-f);assert not live and set(u.agents)==parent and mapping(P,u)
        current=component(u,parent).state();current['fuel']=0;current['tick']=0;current['next_id']=0;assert current==retained
    assert u.state()==row['final'] and dict(counts)==row['rules'];check_ledger(row['initial'],row['final'],counts)
    if 'target' in row:
        Q,qr,_=quote3(Universe.from_state(row['target']));assert rooted(Q,qr)[0]==rooted(G,gr)[0]
    return total

def audit_screen(full=False):
    z=read('g186_extensions.json');raw,base=extensions();assert raw==z['raw'] and len(base)==len(z['rows']);steps=0
    for b,r in zip(base,z['rows']):
        assert all(norm(b[k])==r[k] for k in b);u=Universe.from_state(r['initial']);P=Universe.from_state(r['initial']);hits={h['step']:h for h in r['hits']}
        for i,p in enumerate(r['trace'],1):
            u.rewrite(*p);steps+=1
            if i in hits:
                h=hits[i];assert set(h['parent']) in components(u) and mapping(P,component(u,set(h['parent'])));assert all(canon(Universe.from_state(o))==canon(Universe.from_state(z['outputs'][0]['initial'])) for o in h['other'])
        assert u.state()==r['final']
        if full:assert norm(screen(b))=={k:r[k] for k in ('status','rounds','trace','final','hits','maxcomp')}
    for r in z['outputs']:
        assert norm(classify(Universe.from_state(r['initial'])))=={k:v for k,v in r.items() if k!='initial'}
    return steps

def audit_feedback(full=False):
    z=read('g186_feedback.json');target=Universe.from_state(read('g185_closure.json')['target']);steps=0
    for r in z['rows']:
        u=Universe.from_state(r['initial'])
        for p in r['trace']:u.rewrite(*p);steps+=1
        assert u.state()==r['final'] and len(components(u))==1
        if full:assert norm(exhaustive(Universe.from_state(r['initial']),target,depth=8,cap=1000))==r['search']
    return steps

def demo(full=False):
    rows=read('g186_transducer.json')['rows'];hs=read('g186_hereditary.json')['rows'];allrows=rows+hs;stats=collections.Counter()
    for r in allrows:
        stats['replay_steps']+=replay(r);stats['cycles']+=len(r['cycles']);stats['copies']+=sum(len(c['copies']) for c in r['cycles'])
        for c in r['cycles']:
            stats['emission_steps']+=c['emission_end']-c['start'];stats['copy_steps']+=c['copy_end']-c['emission_end'];stats['erasure_steps']+=c['end']-c['copy_end']
    stats['extension_replay_steps']=audit_screen(full);stats['feedback_replay_steps']=audit_feedback(full);stats['parent_designs']=len(allrows);stats['hereditary_copies']=sum(len(c['copies']) for r in hs for c in r['cycles'])
    return dict(stats=stats,full_search_regeneration=full,persistent_daughter=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--full' in sys.argv),indent=2))
