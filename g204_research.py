"""G-204: boundary-labelled motif extraction, contextual execution and finite module copying."""
import json,collections,random
from genesis_kernel import Universe,ARITY
from g203_research import local
from g203_audit import ball
from g181_research import component,canonical_order
from g064_recurrence import canon,rooted,verify_mapping
from g185_research import fanout,components

def read(p):
    with open(p) as f:return json.load(f)
def dump(p,z):
    with open(p,'w') as f:json.dump(z,f,separators=(',',':'));f.write('\n')
def order_ball(u,a,r=2):
    order=[a];dist={a:0}
    for x in order:
        if dist[x]==r:continue
        for p in range(ARITY[u.agents[x]]+1):
            y=u.wires.get((x,p))
            if y and y[0] not in dist:dist[y[0]]=dist[x]+1;order.append(y[0])
    assert set(order)==ball(u,a,r);return order

def extract(u,root,mode='gamma'):
    order=order_ball(u,root);v=Universe(capacity=20000,fuel=100000);m={a:v.new_agent(u.agents[a]) for a in order};boundary=[]
    for a in order:
        for p in range(ARITY[u.agents[a]]+1):
            y=u.wires[(a,p)]
            if y[0] in m:
                if (a,p)<y:v.connect((m[a],p),(m[y[0]],y[1]))
            else:
                typ=mode if mode!='mixed' else ('gamma' if len(boundary)%2==0 else 'delta')
                b=v.new_agent(typ);port=0 if typ=='epsilon' else 1
                if typ!='epsilon':v.connect((b,0),(b,2))
                v.connect((m[a],p),(b,port));boundary.append(dict(inside=[a,p],outside=list(y),anchor=b,port=port))
    assert len(v.wires)==sum(ARITY[s]+1 for s in v.agents.values());v.validate();return v,m,boundary

def projection(v,anchors):
    # Canonicalize species of passive anchors, retain their labels through rooted traversal.
    s=v.state();s['agents']=[[a,'gamma' if a in anchors else t] for a,t in s['agents']];w=Universe.from_state(s);out=[]
    for ids in components(w):
        tags=[a for a in anchors if a in ids]
        if tags:
            code,order=rooted(w,tags[0]);out.append((code,tuple((anchors.index(a),order.index(a)) for a in tags)))
        else:out.append((canon(component(w,ids)),()))
    return sorted(out,key=repr)

def check_projection(v,u,m,boundary):
    # Actual outer endpoints may belong to the same external agent; ports remain distinct.
    outside={tuple(b['outside']):(b['anchor'],b['port']) for b in boundary};live=set(m);anchors={b['anchor'] for b in boundary}
    assert all(a in u.agents and v.agents[b]==u.agents[a] for a,b in m.items())
    def cv(p):return (m[p[0]],p[1]) if p[0] in live else outside[p]
    expected={}
    for p,q in u.wires.items():
        if p[0] in live or q[0] in live or (p in outside and q in outside):expected[cv(p)]=cv(q)
    actual={p:q for p,q in v.wires.items() if not(p[0] in anchors and q[0]==p[0])}
    assert expected==actual,(expected,actual)

def transfer(source,root,mode='gamma',roundcap=6):
    u=Universe.from_state(source);v,m,bd=extract(u,root,mode);initial=v.state();anchors=[b['anchor'] for b in bd];trace=[];reftrace=[];rounds=[];checks=0;status='round_cap';check_projection(v,u,m,bd);checks+=1
    for _ in range(roundcap):
        pairs=v.active_pairs()
        assert all(not set(p)&set(anchors) for p in pairs)
        if not pairs:status='normal';break
        if len(v.agents)+2*len(pairs)>160:status='population_cap';break
        for a,b in pairs:
            inv={b:a for a,b in m.items()};x,y=inv[a],inv[b];i,j=u.next_id,v.next_id
            assert u.rewrite(x,y)==v.rewrite(a,b);del m[x];del m[y]
            assert u.next_id-i==v.next_id-j;m.update(zip(range(i,u.next_id),range(j,v.next_id)))
            trace.append([a,b]);reftrace.append([x,y]);check_projection(v,u,m,bd);checks+=1
        rounds.append(len(trace))
    return dict(mode=mode,initial=initial,trace=trace,reference_trace=reftrace,reference_final=u.state(),rounds=rounds,final=v.state(),status=status,anchors=anchors,boundary=bd,checks=checks,initial_module=len(order_ball(Universe.from_state(source),root)),final_module=len(v.agents)-len(anchors))

def active_context(source,root,roundcap=6):
    v,m,b=extract(Universe.from_state(source),root,'epsilon');initial=v.state();trace=[];rounds=[];status='round_cap';initial_caps={x['anchor'] for x in b};cross=0
    for _ in range(roundcap):
        ps=v.active_pairs()
        if not ps:status='normal' if v.agents else 'extinct';break
        if len(v.agents)+2*len(ps)>160:status='population_cap';break
        for p in ps:
            cross+=bool(set(p)&initial_caps);v.rewrite(*p);trace.append(list(p))
        rounds.append(len(trace))
    return dict(initial=initial,trace=trace,rounds=rounds,final=v.state(),status=status,initial_cap_interactions=cross)

def collect():
    z=read('g203_evidence.json');p=read('g203_audit.json')['packing'];by={r['root']:r for r in z['growth']};rows=[]
    for rec in p:
        r=by[rec['root']];u=Universe.from_state(r['initial'])
        for a,b in r['trace'][:r['rounds'][rec['round']-1]]:u.rewrite(a,b)
        chosen=rec['chosen'][:2];assert len(chosen)>=1
        for a in chosen:
            assert repr(local(u,a,2))==rec['motif'];src=u.state();g=transfer(src,a);d=transfer(src,a,'delta');mix=transfer(src,a,'mixed');e=active_context(src,a)
            assert g['trace']==d['trace']==mix['trace'];assert projection(Universe.from_state(g['final']),g['anchors'])==projection(Universe.from_state(d['final']),d['anchors'])==projection(Universe.from_state(mix['final']),mix['anchors'])
            rows.append(dict(source_root=rec['root'],round=rec['round'],root=a,motif=rec['motif'],source=src,passive=[g,d,mix],active=e))
    return rows

def replicate(r,seed):
    p=r['passive'][0];orig=Universe.from_state(p['initial']);z=fanout(orig,1,seed);u=Universe.from_state(z['machine_final']);order=canonical_order(orig);out=[];trace=[]
    for ids in z['machines']:
        m=dict(zip(order,ids));ref=Universe.from_state(p['initial']);old=set(ids);start=len(trace)
        for a,b in p['trace']:
            i,j=ref.next_id,u.next_id;assert ref.rewrite(a,b)==u.rewrite(m[a],m[b]);trace.append([m[a],m[b]]);m.update(zip(range(i,ref.next_id),range(j,u.next_id)))
        live={m[a] for a in ref.agents};assert verify_mapping(ref,component(u,live),{a:m[a] for a in ref.agents});assert not any(a in live and b not in live for (a,_),(b,_) in u.wires.items());out.append(dict(ids=sorted(live),steps=len(trace)-start,turnover=len(old-live)))
    assert set(u.agents)==set(sum((x['ids'] for x in out),[]));return dict(source_root=r['source_root'],root=r['root'],construction=z,operation_trace=trace,outputs=out,final=u.state())

def run():
    rows=collect();print('extracted',len(rows),'passive_steps',sum(len(p['trace']) for r in rows for p in r['passive']),flush=True)
    # Select distinct motifs with actual internal work and modest finite decoder cost.
    candidates=sorted((r for r in rows if r['passive'][0]['trace']),key=lambda r:(len(r['passive'][0]['initial']['agents']),-len(r['passive'][0]['trace']),r['source_root'],r['root']));seen=set();rep=[]
    for r in candidates:
        if r['motif'] in seen:continue
        seen.add(r['motif']);rep.append(replicate(r,204001+len(rep)));print('replicate',len(rep),rep[-1]['construction']['n'],len(rep[-1]['operation_trace']),flush=True)
        if len(rep)==4:break
    dump('g204_evidence.json',dict(rows=rows,replication=rep));return rows,rep
if __name__=='__main__':run()
