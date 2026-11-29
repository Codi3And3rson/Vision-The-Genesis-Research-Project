"""Refine present-only signatures and physically test blind relay placement."""
import json,itertools,random,hashlib
from collections import defaultdict,Counter
from g142_acquire import acquire,outcomes,classify,extend,frontier
from g140_fingerprint import rotations
from g135_identity import clone
from g136_interfaces import cut,wirelist
from g136_cores import components
from g141_match import build
from g139_search import classify as native_classify
from g138_signals import delayed

GOOD={'0123','0213','0312'}
def neighborhood(u,aa,radius):
    # Ordered roots and port traversal; no allocation-ID dependence.
    ids={a:i for i,a in enumerate(aa)};nodes=list(aa);dist={a:0 for a in aa};rows=[]
    for a in nodes:
        if dist[a]>=radius:continue
        row=[]
        for p in range(3):
            v=u.wires.get((a,p))
            if v is None:row.append(None);continue
            b,q=v
            if b not in ids:ids[b]=len(nodes);nodes.append(b);dist[b]=dist[a]+1
            row.append((ids[b],q,u.agents[b]))
        rows.append((ids[a],u.agents[a],row))
    return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()

def blind_root(parent,aa,choice,assignment):
    # Same initial geometry as G141, but never accesses future partners.
    d=choice['branches'][0];u=clone(d['initial']);sel=d['selector'];f=[u.wires[x,i] for x in sel for i in (1,2)]
    for x,y in wirelist(u):
        if x[0] in sel or y[0] in sel:cut(u,x,y)
    for x in sel:del u.agents[x]
    pm={x:u.new_agent(s) for x,s in sorted(parent.agents.items())}
    for (x,i),(y,l) in wirelist(parent):u.connect((pm[x],i),(pm[y],l))
    rs=[[u.new_agent('delta') for _ in range(2)] for a in aa]
    for a,rr in zip(aa,rs):
        for i,r in enumerate(rr,1):
            x=(pm[a],i);b=u.wires[x];cut(u,x,b);u.connect(x,(r,0));u.connect((r,1),b)
    for i,r in enumerate(rs):u.connect((r[0],2),f[assignment[i]])
    for a,b in ((0,1),(2,3)):u.connect((rs[a][1],2),(rs[b][1],2))
    u.validate();assert len(components(u))==1
    return u

def run():
    cores={r['id']:r for r in json.load(open('g136_cores.json'))['rows']};fixed=tuple(tuple(tuple(x) for x in s) for s in json.load(open('g142_acquire.json'))['fixed_signature']);choice=json.load(open('g137_selector.json'))['rows'][1];groups=defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)));samples={};records=[];rng=random.Random(142099);contexts={};base_assign=(0,2,3,1) # 0123 -> delta, 0213 -> gamma
    def visit(pid,split,key,w):
        u=clone(w['initial']);cands=list(acquire(u));
        if not cands:return
        try:death=outcomes(w)
        except AssertionError:w=extend(w);death=outcomes(w)
        contexts[key]=w
        for sig,aa in cands:
            code,ks=classify(aa,death);hs=[neighborhood(u,aa,r) for r in (1,2,3,4)]
            records.append(dict(parent=pid,split=split,key=key,order=aa,outcome=code,phases=ks,hashes=hs,fixed=sig==fixed))
            for r,h in enumerate(hs,1):groups[r,h][split][pid][code]+=1
            samples.setdefault((pid,code,split),(key,aa,ks))
    for r in json.load(open('g140_reorder.json'))['rows']:
        for j,w,_ in rotations(r['witness']):visit(r['parent'],'train',f"{r['parent']}:old:{r['trial']}:{j}",w)
    frozen=[]
    for (r,h),g in groups.items():
        for a,b in itertools.combinations(g['train'],2):
            x,y=g['train'][a],g['train'][b]
            if len(x)==len(y)==1 and set(x)<=GOOD and set(y)<=GOOD and set(x)!=set(y):frozen.append((r,h,a,b,next(iter(x)),next(iter(y))))
    print('depth rules',len(frozen),flush=True)
    # Independent new holdout, different seed and execution lengths.
    for pid,r in cores.items():
        for i in range(40):visit(pid,'holdout',f'{pid}:new2:{i}',frontier(r['core'],rng,20+3*i))
        print('depth holdout',pid,flush=True)
    rules=[]
    for r,h,a,b,ca,cb in frozen:
        g=groups[r,h];x=g['holdout'].get(a,{});y=g['holdout'].get(b,{})
        status='confirmed' if set(x)=={ca} and set(y)=={cb} else 'contradicted' if set(x)-{ca} or set(y)-{cb} else 'unobserved'
        rules.append(dict(radius=r,hash=h,parents=[a,b],expected=[ca,cb],train=[dict(g['train'][a]),dict(g['train'][b])],holdout=[dict(x),dict(y)],status=status))
    depth=[]
    for r in (1,2,3,4):
        gs=[g for (rr,h),g in groups.items() if rr==r];train=[g['train'] for g in gs if g['train']];amb=sum(len(c)>1 for g in train for c in g.values());pure=sum(len(c)==1 and set(c)<=GOOD for g in train for c in g.values());cross=sum(len(g)>1 for g in train)
        depth.append(dict(radius=r,train_signatures=len(train),all_signatures=len(gs),cross_parent_train_signatures=cross,ambiguous_parent_signature_pairs=amb,pure_valid_parent_signature_pairs=pure,matched_rules=sum(z['radius']==r for z in rules)))
    # Physically attach the fixed geometry to representative cases, including failures.
    blind=[];realized=[];selected=set()
    # Prefer distinct parent/outcome/split representatives of the previously fixed G141 star.
    for row in records:
        if not row['fixed']:continue
        key=(row['parent'],row['outcome'],row['split']);
        if key in selected:continue
        selected.add(key);w=contexts[row['key']];aa=tuple(row['order']);root=blind_root(clone(w['initial']),aa,choice,base_assign);code=row['outcome'];info=dict(**row,assignment=base_assign,initial=root.state())
        if code in ('0123','0213'):
            try:
                rr=build(cores[row['parent']],w,(row['key'],0,aa,row['phases']),choice,base_assign);assert rr['initial']==root.state();rr['trials']=[delayed(rr,rng,d,128) for d in (0,32,128)];realized.append(rr);info.update(status='certified_bounded',daughter_ceiling=rr['daughter_ceiling']);print('positive',key,rr['daughter_ceiling'],flush=True)
            except (AssertionError,KeyError,ValueError) as e:info.update(status='build_failed',error=repr(e))
        else:
            # Use the same native topology with no repair or correction, not the parent-only reference prediction.
            res=native_classify(clone(root),rng,limit=64);info.update(status=res['status'],classification=res);print('blind',key,res['status'],flush=True)
        blind.append(info)
    return dict(depth=depth,rules=rules,records=records,blind=blind,realized=realized,holdout_frontiers=200)
if __name__=='__main__':
    z=run();json.dump(z,open('g142_context.json','w'),indent=2);print(z['depth'],Counter(r['status'] for r in z['blind']),flush=True)
