"""Endpoint-strand necessary conditions, independent of SMT/native topology.
Each internal mixed birth wire joins two auxiliary origins; annihilation
splices join origins at their death; mixed transfer carries an origin to a
child principal.  Periodic phase paths must end at the same principal event
occurrence, with every splice earlier than that occurrence.
"""
from g129_lineage import *
from g128_balance import mandatory

def endpoint_graph(spec):
    order=spec['order'];T=len(order);mp=[i for i,k in enumerate(order) if k=='M'];idx={t:i for i,t in enumerate(mp)}
    assert not spec.get('scaffold');b={(s,a):mp[a//2] for s in ('g','d') for a in range(2*len(mp))};death={};cons={};lag={};extra={(s,a):v for s,a,v in spec['delays']}
    for s in ('g','d'):
        slots=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==s.upper() else 0)]
        for i,a in zip(slots,spec[s]):cons.setdefault(i,[]).append((s,a));death[s,a]=i;lag[s,a]=extra.get((s,a),0)+int(i<=b[s,a])
    # Origin x=(species, birth-slot, auxiliary-index 1/2).
    vertices=[(*s,i) for s in b for i in (1,2)];born={};splice={};term={}
    for x in vertices:
        s,a,i=x;other='g' if s=='d' else 'd';born[x]=(other,2*(a//2)+i-1,a%2+1)
        t=death[s,a]
        if order[t]=='M':
            child=(other,2*idx[t]+i-1);j=death[child];term[x]=(j,lag[s,a]+lag[child],child)
        else:
            p,q=cons[t];partner=q if p==(s,a) else p;z=3-i if s=='g' else i
            splice[x]=((*partner,z),lag[s,a]-lag[partner],t,lag[s,a])
    assert all(born[born[x]]==x for x in vertices)
    assert all(splice[y][0]==x and splice[y][1]==-k for x,(y,k,t,l) in splice.items())
    assert len(term)==2*T
    return T,b,death,lag,born,splice,term

def audit(spec):
    T,b,death,lag,born,splice,term=endpoint_graph(spec);rows=[];seen=set();routes=[];stats=Counter()
    for x,(t,k,child) in term.items():
        if x in seen:continue
        y=x;cohort=0;path=[];sp=[];seen.add(x);visited=set()
        while True:
            assert y not in visited;visited.add(y);path.append([list(y),cohort]);z=born[y];path.append([list(z),cohort]);
            if z in term:break
            nxt,shift,phase,l=splice[z];sp.append([phase,cohort+l]);y=nxt;cohort+=shift
        seen.add(z);j,h,other=term[z];target=t+T*k;end=j+T*(cohort+h)
        pair=t==j;timing=target==end;causal=all(p+T*l<target for p,l in sp)
        # For a principal path, source birth times also precede consumption.
        birth_ok=all(b[tuple(v[:2])]+T*l<target for v,l in path)
        stats['paths']+=1;stats['phase_mismatch']+=not pair;stats['timing_mismatch']+=not timing;stats['late_splice']+=not causal;stats['late_birth']+=not birth_ok
        rows.append(dict(start=x,end=z,start_child=child,end_child=other,start_event=[t,k],end_event=[j,cohort+h],splices=sp,path=path,phase_match=pair,time_match=timing,causal=causal,birth_ok=birth_ok))
    # Unused components are closed in the phase graph. Record winding.
    used={tuple(v) for r in rows for v,_ in r['path']};remaining=set(born)-used
    while remaining:
        x=min(remaining);y=x;k=0;path=[];sp=[]
        while True:
            path.append(y);z=born[y];path.append(z);nxt,shift,phase,l=splice[z];sp.append([phase,k+l]);k+=shift;y=nxt
            if y==x:break
        assert set(path)<=remaining;remaining-=set(path);routes.append(dict(path=path,winding=k,splices=sp))
    ok=not any(stats[k] for k in ('phase_mismatch','timing_mismatch','late_splice','late_birth'))
    return dict(valid=ok,stats=dict(stats),principal_paths=rows,closed_components=routes)

def controls():
    stats=Counter();rows=[]
    cs=list(catalogue())+[r['witness'] for r in read('g129_synthesis.json')['pinned']]
    for i,c in enumerate(cs):
        z=extract(c)
        if z['permanent']:continue
        a=audit(z['spec']);assert a['valid'],(i,z['spec'],a)
        stats.update(a['stats']);stats['records']+=1;stats['cycles']+=len(a['closed_components']);rows.append(dict(index=i,spec=z['spec'],audit=a))
    return dict(stats=dict(stats),rows=rows)

def screen():
    stats=Counter();rows=[]
    for r in read('g128_catalogue.json')['rows']:
        a=audit(r['spec']);stats['templates']+=1;stats['full_cover']+=not r['cover']['uncovered'];stats['passes']+=a['valid'];stats['full_passes']+=a['valid'] and not r['cover']['uncovered'];stats['phase_pass']+=a['stats']['phase_mismatch']==0
        for k,v in a['stats'].items():stats[k]+=v
        rows.append(dict(spec=r['spec'],full_cover=not r['cover']['uncovered'],valid=a['valid'],stats=a['stats']))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    for job in ('controls','screen'):
        z=globals()[job]();write('g130_'+job+'.json',z);print(job,z['stats'],flush=True)
