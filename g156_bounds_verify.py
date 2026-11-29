"""Independent daughter-bound calculation and native outgoing-lineage audit."""
from g156_skeleton import *
from g156_lineage import frontier,obligations
from functools import lru_cache

def native_birth_geometry():
    u=Universe(capacity=64,fuel=100);a=u.new_agent('gamma');b=u.new_agent('delta');u.connect((a,0),(b,0));n=u.next_id;u.rewrite(a,b)
    types=[u.agents[n+i] for i in range(4)];links=[((x[0]-n,x[1]),(y[0]-n,y[1])) for x,y in wires(u)];return types,links

def independent_bound(d):
    ts,links=native_birth_geometry();ids=list(sorted(d.agents));ix={a:i for i,a in enumerate(ids)};opts=collections.defaultdict(set);groups=[]
    for k in range(1,5):
        for aa in itertools.combinations(ids,k):
            for slots in itertools.permutations(range(4),k):
                z=dict(zip(slots,aa))
                if any(d.agents[a]!=ts[i] for i,a in z.items()):continue
                if any(i in z and j in z and d.wires.get((z[i],p))!=(z[j],q) for (i,p),(j,q) in links):continue
                forced=set()
                for (i,p),(j,q) in links:
                    if j in z and i not in z:i,j,p,q=j,i,q,p
                    if i not in z or j in z:continue
                    v=d.wires.get((z[i],p))
                    if v is None or v[1]!=0 or d.agents[v[0]]!=ts[i]:forced.add(j)
                B=sum(1<<ix[a] for a in aa);G=sum(ts[j]=='gamma' for j in forced);D=sum(ts[j]=='delta' for j in forced);groups.append(z)
                for a in aa:opts[ix[a]].add((B,G,D))
    pop=collections.Counter(d.agents.values());g=pop['gamma'];dd=pop['delta'];full=(1<<len(ids))-1;tests=[]
    for M in range(max(g,dd),max(g,dd)+30,2):
        if M-(g+dd)//2<1:continue
        @lru_cache(None)
        def feasible(mask,births,ga,da):
            if mask==0:return True
            if births<1 or ga<0 or da<0:return False
            b=(mask&-mask).bit_length()-1
            return any(feasible(mask^m,births-1,ga-a,da-c) for m,a,c in opts[b] if m&mask==m and a<=ga and c<=da)
        ok=feasible(full,M,M-g,M-dd);tests.append(dict(mixed=M,admitted=ok,states=feasible.cache_info().currsize))
        if ok:return dict(minimum_mixed=M,minimum_events=2*M-(g+dd)//2,tests=tests,group_injections=len(groups))
    raise AssertionError('no lower-bound partition')

def audit_trace(root,trace,final,stats):
    u=clone(root);born={};death={};events=[];traps=[]
    for t,p in enumerate(trace):
        p=tuple(p);a,b=p;sp=u.agents[a];rule='M' if sp!=u.agents[b] else sp[0].upper();n=u.next_id
        if rule=='M':
            if sp=='delta':a,b=b,a
            for x,j in [(a,0),(b,2)]:
                for k in (1,2):
                    y=u.wires.get((x,k))
                    if y and y[0] not in p and y[1]!=0:traps.append((t,y,n+j+k-1))
        death.update({x:t for x in p});u.rewrite(*p);new=list(range(n,u.next_id));events.append((rule,new));born.update({v:(t,j) for j,v in enumerate(new)});stats['native_steps']+=1
    assert u.state()==final
    for t,p,z in traps:
        if p[0] not in u.agents:continue
        assert z in u.agents and u.wires[p]==(z,0);stats['persistent_principal_traps']+=1
    for part in components(u):
        if not part or not part<=set(born):continue
        d=sub(u,part);grouped=collections.defaultdict(dict)
        for a in part:
            t,j=born[a];grouped[t][j]=a
        for t,g in grouped.items():
            for j,ob in obligations(d,g).items():
                y=events[t][1][j];assert y in death and death[y]>t;stats['mandatory_sibling_consumptions']+=1;tt=death[y];rule,new=events[tt]
                if rule=='M':
                    assert not ob['forced_ann'];assert all(new[k]==a for k,a in ob['expected'].items());stats['sibling_mixed_transfers']+=1
                else:stats['sibling_annihilations']+=1
            stats['output_birth_groups']+=1
        stats['all_born_components']+=1

def run():
    cores={r['id']:clone(r['min_state']) for r in load('g136_cores.json')['rows']};rows=[];stats=collections.Counter()
    for id,d in cores.items():
        z=independent_bound(d);b=frontier(d,daughter_groups(d));assert z['minimum_mixed']==b['minimum_mixed'] and z['minimum_events']==b['minimum_events'];assert z['group_injections']==len(daughter_groups(d));rows.append(dict(id=id,**z));print('independent',id,z,flush=True)
    for r in load('g155_birth.json')['rows']:
        audit_trace(r['root'],r['trace'],r['final'],stats)
        for t in r['trials']:audit_trace(r['root'],t['trace'],t['final'],stats)
    return dict(bounds=rows,trace_audit=dict(stats))
if __name__=='__main__':
    z=run();dump('g156_bounds_verify.json',z);print(z['trace_audit'])
