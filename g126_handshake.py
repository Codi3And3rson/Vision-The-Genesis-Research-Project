"""Exact finite-lifetime principal ancestry handshake. No native rule changes."""
from g126_combine import *

def handshake(spec):
    order=spec['order'];M=[i for i,k in enumerate(order) if k=='M'];delay={(s,b):v for s,b,v in spec['delays']};consume={};birth={};death={}
    for j,i in enumerate(M):
        for sp in ('g','d'):
            for a in (2*j,2*j+1):birth[sp,a]=i
    for sp in ('g','d'):
        slots=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp.upper() else 0)]
        for i,a in zip(slots,spec[sp]):consume.setdefault(i,{}).setdefault(sp,[]).append((sp,a));death[sp,a]=i
    lag={s:delay.get(s,0)+int(death[s]<=b) for s,b in birth.items()};rows=[]
    for j in M:
        g,d=consume[j]['g'][0],consume[j]['d'][0];dp=consume[birth[g]]['d'][0];gp=consume[birth[d]]['g'][0]
        gd=(birth[dp],lag[g]+lag[dp]);gg=(birth[gp],lag[d]+lag[gp]);time=gd==gg;ports_match=g[1]%2==gp[1]%2 and d[1]%2==dp[1]%2
        rows.append(dict(phase=j,consumed=[g,d],parents=[dp,gp],grandparents=[gd,gg],time_match=time,ports_match=ports_match,clean=time and ports_match))
    return dict(rows=rows,requires_return=[r['phase'] for r in rows if not r['clean']])

def verify(c):
    z=extract(c);h=handshake(z['spec']);a=analyse(z['initial'],z['trace'],z['mapping']);actual=sorted({j for i,j in a['directed_to_mixed']});assert h['requires_return']==actual,(h,actual,z['spec']);return h,a['stats'],z

def controls():
    records=[];stats=Counter();hist=Counter()
    groups={'lineage':read('g122_lineage.json')['rows'],'near':[r['unrestricted_witness'] for r in read('g122_near.json')['rows'] if r.get('unrestricted')=='sat'],'long':[r['plain']['witness'] for r in read('g123_search.json')['rows'] if 'plain' in r],'saturated':[r['models'][0]['witness'] for r in read('g125_models.json')['rows']],'composed':[r['control'] for r in read('g126_combine.json')['rows'] if r['control']]}
    for group,cs in groups.items():
        for i,c in enumerate(cs):
            h,a,z=verify(c);stats['records']+=1;stats['mixed_phases']+=len(h['rows']);stats['return_targets']+=len(h['requires_return']);stats['directed_outputs']+=a.get('directed_ann_outputs',0);stats[group]+=1;hist[len(h['requires_return'])]+=1;records.append(dict(group=group,index=i,handshake=h,routes=a))
    return dict(stats=dict(stats),hist=dict(hist),rows=records)

def catalogue():
    rows=[];hist=Counter();stats=Counter();seen=set()
    for f in ('g125_search.json','g125_remaining.json','g126_search.json','g126_combine.json'):
        for r in read(f)['rows']:
            s=r['spec'];key=json.dumps(s,sort_keys=True)
            if key in seen:continue
            seen.add(key);h=handshake(s);n=len(h['requires_return']);M=len(h['rows']);hist[M,n]+=1;stats['templates']+=1;stats['no_return']+=n==0;stats['exactly_one_return']+=n==1;stats['over_budget']+=n>M//2;rows.append(dict(source=f,index=r.get('index'),spec=s,required=n))
    return dict(stats=dict(stats),hist=[[*k,n] for k,n in sorted(hist.items())],rows=rows)

def targeted_specs():
    # Systematically perturb birth assignments and delays in actual 8-phase realizations.
    # Cheap handshake filtering BEFORE any symbolic wire synthesis.
    rng=random.Random(126003);stats=Counter();hist=Counter();seen=set();chosen=[]
    controls=[r['control']['spec'] for r in read('g126_combine.json')['rows'] if r['control']]+[r['spec'] for r in read('g123_search.json')['rows'] if r['group']=='known_unrolled' and len(r['spec']['order'])==8]
    for i,s in enumerate(controls):
        edits=[]
        for sp in ('g','d'):
            for a,b in combinations(range(8),2):
                q=deepcopy(s);q[sp][a],q[sp][b]=q[sp][b],q[sp][a];edits.append(q)
            for a in range(8):
                q=deepcopy(s);ds={(x,y):v for x,y,v in q['delays']};slot=(sp,a);ds[slot]=ds.get(slot,0)+1;q['delays']=[[*x,v] for x,v in ds.items()];edits.append(q)
        # Mixed paired swaps can change both ends of a directed ancestry.
        for _ in range(100):
            q=deepcopy(s)
            for sp in ('g','d'):
                a,b=rng.sample(range(8),2);q[sp][a],q[sp][b]=q[sp][b],q[sp][a]
            edits.append(q)
        for q in edits:
            q['delays']=sorted(q['delays']);key=json.dumps(q,sort_keys=True)
            if key in seen:continue
            seen.add(key);h=handshake(q);n=len(h['requires_return']);hist[n]+=1
            if n!=1:continue
            stats['qualifying']+=1
            # Retain all unique qualifying templates for solver; report cap explicitly if needed.
            chosen.append(dict(group='handshake_target',source=i,spec=q,handshake=h))
    return dict(stats=dict(stats)|dict(generated=len(seen)),hist=dict(sorted(hist.items())),rows=chosen)

def target_query(row):
    st,ev,m=build(row['spec']);s,names=encode(st,ev,m,False);s+='\n'+budget(st,ev,1);sol=Solver();status,model=sol.run(s,names,timeout=3500);out={**row,'budget':status}
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);h,a,z=verify(c);assert len(h['requires_return'])==1;out.update(witness=c,routes=a,connected=connected(u),replay=repeat_fixed(c,32));pr,ar,full=entry_constraints(st,ev,m,row['spec']['order']);status,model=sol.run(s+'\n'+pr+'\n(assert '+full+')',names,timeout=6000);out['compensated']=status
        if status=='sat':
            u,tr,c=materialize(st,ev,m,model);assert analyse(c['initial'],tr,m)['stats']['gain']==0;out['compensated_witness']=c;out['quotient']=quotient(u,limit=4096,bound=128)
    else:out['compensated']='implied_unsat' if status=='unsat' else 'unknown'
    return out

def target():
    spec=targeted_specs();print(spec['stats'],spec['hist'],flush=True);rs=spec['rows'];# deterministic bounded selection spread across source families
    if len(rs)>240:rs=rs[::(len(rs)+239)//240]
    rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(target_query,rs,chunksize=1):
            rows.append(r);stats['budget_'+r['budget']]+=1;stats['compensated_'+r['compensated']]+=1
            if len(rows)%20==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats)|dict(eligible=len(spec['rows']),tested=len(rows),generated=spec['stats']['generated']),hist=spec['hist'],rows=rows)
if __name__=='__main__':
    import sys
    job=sys.argv[1];r=globals()[job]();write('g126_'+job+'.json',r);print(r['stats'],flush=True)
