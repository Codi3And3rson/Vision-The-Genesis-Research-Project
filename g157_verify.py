"""Independent enumeration of reduced-264 constraints and native mark audit."""
from g156_skeleton import *
from g156_bounds_verify import native_birth_geometry
from functools import lru_cache
from g157_inverse import compatible,marks

def independent(d,M):
    types,links=native_birth_geometry();ids=sorted(d.agents);bit={x:1<<i for i,x in enumerate(ids)};opts=collections.defaultdict(list);pop=collections.Counter(d.agents.values());bud={s:(M-pop[s])//2 for s in ('gamma','delta')};stats=collections.Counter()
    # Generate groups independently by selecting a set of daughter agents,
    # then injecting it into the native measured birth slots.
    for size in range(1,5):
        for aa in itertools.combinations(ids,size):
            for slots in itertools.permutations(range(4),size):
                g=dict(zip(slots,aa));
                if any(d.agents[a]!=types[j] for j,a in g.items()):continue
                if any(i in g and j in g and d.wires.get((g[i],p))!=(g[j],q) for (i,p),(j,q) in links):continue
                ms=collections.defaultdict(dict);wants=collections.defaultdict(dict);bad=set()
                for (i,p),(j,q) in links:
                    if j in g and i not in g:i,j,p,q=j,i,q,p
                    if i not in g or j in g:continue
                    x=(g[i],p);ms[j][q]=x;y=d.wires.get(x)
                    if y is None or y[1]!=0 or d.agents[y[0]]!=types[i]:bad.add(j)
                    else:wants[j][i]=y[0]
                b=sum(bit[a] for a in aa);a=sum(types[j]=='gamma' for j in bad);c=sum(types[j]=='delta' for j in bad);opts[b&-b].append((b,g,dict(ms),dict(wants),bad,a,c))
    @lru_cache(None)
    def count(mask,n,a,c):
        if not mask:return 1
        if n==0:return 0
        return sum(count(mask^b,n-1,a-x,c-y) for b,g,ms,w,bad,x,y in opts[mask&-mask] if b&mask==b and x<=a and y<=c)
    @lru_cache(None)
    def can_pair(sp,marks,k):
        if not marks:return True
        if k==0 or len(marks)>2*k:return False
        a=dict(marks[0]);others=marks[1:]
        if can_pair(sp,others,k-1):return True
        for j,b in enumerate(others):
            b=dict(b);ok=all(d.wires.get(x)==b[p if sp=='delta' else 3-p] for p,x in a.items() if (p if sp=='delta' else 3-p) in b)
            if ok and can_pair(sp,others[:j]+others[j+1:],k-1):return True
        return False
    def admit(path):
        owner={a:(i,j) for i,(_,g,*_) in enumerate(path) for j,a in g.items()};required=collections.defaultdict(list);optional=[]
        for i,(_,g,ms,w,bad,_,__) in enumerate(path):
            for j,m in ms.items():
                targets=[owner[a] for a in w.get(j,{}).values()];ix={t[0] for t in targets};sp=types[j];key=tuple(sorted(m.items()))
                if j in bad or len(ix)!=1 or i in ix or any(owner[a][1]!=k for k,a in w.get(j,{}).items()):required[sp].append(key)
                else:optional.append((sp,i,next(iter(ix)),key))
        def ok():return all(can_pair(s,tuple(sorted(required[s])),bud[s]) for s in bud)
        if not ok():return False
        # Independently enumerate all assignments and check graph acyclicity
        # by Kahn elimination after each complete assignment.
        for mask in range(1<<len(optional)):
            f={s:list(required[s]) for s in bud};used=set();edges=[];valid=True
            for j,(s,i,t,m) in enumerate(optional):
                if mask>>j&1:
                    if (s,t) in used:valid=False;break
                    used.add((s,t));edges.append((i,t))
                else:f[s].append(m)
            if not valid:continue
            rem=set(range(len(path)))
            while rem:
                ready=rem-{b for a,b in edges if a in rem}
                if not ready:break
                rem-=ready
            if rem:continue
            if all(can_pair(s,tuple(sorted(f[s])),bud[s]) for s in bud):return True
        return False
    def rec(mask,n,a,c,path):
        if not mask:
            stats['partitions']+=1;stats['admitted']+=admit(path);return
        for row in opts[mask&-mask]:
            b,g,ms,w,bad,x,y=row
            if b&mask==b and x<=a and y<=c and count(mask^b,n-1,a-x,c-y):rec(mask^b,n-1,a-x,c-y,path+[row])
    full=(1<<len(ids))-1;total=count(full,M,2*bud['gamma'],2*bud['delta']);rec(full,M,2*bud['gamma'],2*bud['delta'],[]);assert total==stats['partitions'];return dict(stats,matching_cache=can_pair.cache_info().currsize)

def audit(root,trace,final,stats):
    u=clone(root);born={};births={};dead={};kinds={}
    for t,p in enumerate(trace):
        p=tuple(p);kinds[t]='M' if u.agents[p[0]]!=u.agents[p[1]] else u.agents[p[0]];n=u.next_id;dead.update({a:t for a in p});u.rewrite(*p);ids=list(range(n,u.next_id));births[t]=ids;born.update({a:(t,i) for i,a in enumerate(ids)});stats['native_steps']+=1
    assert u.state()==final
    for part in components(u):
        if not part<=set(born):continue
        d=sub(u,part);groups=collections.defaultdict(dict)
        for a in part:
            t,j=born[a];groups[t][j]=a
        marked=collections.defaultdict(list)
        for t,g in groups.items():
            for j in range(4):
                if j in g:continue
                m=marks(g,j)
                if not m:continue
                z=births[t][j];e=dead[z]
                if kinds[e]=='M':stats['mixed_slots']+=1
                else:marked[e].append(m);stats['ann_slots']+=1
        for e,ms in marked.items():
            assert len(ms)<=2
            if len(ms)==2:
                assert compatible(d,kinds[e],*ms);stats['paired_marked_annihilations']+=1
                stats['direct_splices']+=sum((i if kinds[e]=='delta' else 3-i) in ms[1] for i in ms[0])
        stats['all_born_components']+=1

def run():
    r=load('g136_cores.json')['rows'][2];d=clone(r['min_state']);z=independent(d,12);p=load('g157_264.json')['rows'][0];assert z['partitions']==p['prior_admissible'] and z['admitted']==p['stats']['admitted'];print('independent',z,flush=True);s=collections.Counter()
    for r in load('g155_birth.json')['rows']:
        audit(r['root'],r['trace'],r['final'],s)
        for t in r['trials']:audit(r['root'],t['trace'],t['final'],s)
    print('native audit',dict(s),flush=True);return dict(independent=z,audit=dict(s))
if __name__=='__main__':dump('g157_verify.json',run())
