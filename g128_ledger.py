"""Sign-resolved slack accounting for binary periods. Kernel unchanged."""
from g128_search import *
from g064_recurrence import matchings

def ledger_step(u,p):
    v,z=transition(u,p);kind=z['rule'];before=Counter(sign(u.agents[x[0]],x[1]) for x,y in edges(u) if not oriented(u,(x,y)));after=Counter(sign(v.agents[x[0]],x[1]) for x,y in edges(v) if not oriented(v,(x,y)))
    if kind=='gamma-delta':
        assert before==after;return v,None
    s=sign(u.agents[p[0]],0);aux=-s;principal=z['principal'];old=edges(u);bd={(a,i) for a in p for i in (1,2)}
    affected=[w for w in old if any(x in bd for x in w)];D=sum(not oriented(u,w) for w in affected)
    assert all(sign(u.agents[w[0][0]],w[0][1])==aux for w in affected if not oriented(u,w))
    B=sum(c['directed_inputs']==2 for c in z['components']);R=sum(c['directed_output'] for c in z['components']);Q=sum(c['directed_inputs']==1 and not c['directed_output'] for c in z['components'])
    C=sum(len(c['ends'])==2 and c['directed_inputs']==0 for c in z['components']);H=D-C;X=H-R
    assert X>=0 and Q>=0
    assert after[s]-before[s]==B-1 and after[aux]-before[aux]==-H
    assert all(c['directed_inputs']!=1 or c['directed_output'] or len(c['ends'])==1 for c in z['components'])
    L=sum(c['directed_inputs']-c['directed_output'] for c in z['components']);assert L==2*B+Q
    free=lambda a:Counter(sign(k,i) for x,k in a.agents.items() for i in range(3) if (x,i) not in a.wires)
    f,ff=free(u),free(v);loss=sum(f.values())-sum(ff.values());assert loss>=0
    assert ff[s]-f[s]==Q and ff[aux]-f[aux]==-Q-loss
    return v,dict(s=s,B=B,R=R,Q=Q,H=H,X=X,L=L,slack=4-2*R-L,free_loss=loss)

def period(c):
    u=clone(c['initial']);v=clone(u);groups={s:Counter() for s in (1,-1)};M=0;rows=[]
    for i,p in enumerate(c['trace']):
        v,a=ledger_step(v,p)
        if a is None:M+=1;continue
        groups[a['s']].update({k:w for k,w in a.items() if k!='s'});groups[a['s']]['A']+=1;rows.append(dict(phase=i,**a))
    assert verify_mapping(u,v,{int(a):b for a,b in c['mapping'].items()});assert all(g['A']*2==M for g in groups.values())
    total=groups[1]+groups[-1];assert total['free_loss']==0 and groups[1]['Q']==groups[-1]['Q'];sigma=M-2*total['R'];assert total['slack']==sigma==2*total['X']+total['Q']
    for s,g in groups.items():
        assert g['B']==g['A']+groups[-s]['H'];assert g['slack']==sigma-2*groups[-s]['X']-g['Q']==2*g['X']+g['Q']
    closed=len(u.wires)==3*len(u.agents)
    if closed:assert not total['Q'] and sigma==2*total['X']
    return dict(M=M,R=total['R'],sigma=sigma,X=total['X'],Q=total['Q'],closed=closed,groups={str(s):dict(g) for s,g in groups.items()},events=rows)

def experiment():
    stats=Counter();hist=Counter();ex={}
    for kind in ('gamma','delta'):
        for n in (2,3,4):
            for tail in product(('gamma','delta'),repeat=n-2):
                ps=[(a,i) for a in range(1,n+1) for i in range(3) if (a,i) not in ((1,0),(2,0))]
                for ws in matchings(ps,n<4):
                    u=Universe(capacity=32,fuel=32)
                    for k in (kind,kind)+tail:u.new_agent(k)
                    u.connect((1,0),(2,0))
                    for x,y in ws:u.connect(x,y)
                    v,a=ledger_step(u,(1,2));stats['local_cases']+=1;hist[a['R'],a['X'],a['Q'],a['slack']]+=1
                    ex.setdefault(str((a['R'],a['X'],a['Q'],a['slack'])),dict(initial=u.state(),pair=[1,2],ledger=a))
    certs=[r for r in read('g122_lineage.json')['rows']]+[r['unrestricted_witness'] for r in read('g122_near.json')['rows'] if r.get('unrestricted')=='sat']+[r['plain']['witness'] for r in read('g123_search.json')['rows'] if 'plain' in r]+[r['models'][0]['witness'] for r in read('g125_models.json')['rows']]+[r['certificate']['witness'] for r in read('g126_witness.json')['rows']]+[c for g,c in sources() if g=='composed']
    rows=[];ph=Counter()
    for c in certs:
        z=period(c);rows.append(z);stats['period_records']+=1;stats['period_events']+=2*z['M'];stats['closed_periods']+=z['closed'];ph[z['M'],z['R'],z['sigma'],z['X'],z['Q']]+=1
    return dict(stats=dict(stats),local_hist=[[ *k,v] for k,v in sorted(hist.items())],period_hist=[[*k,v] for k,v in sorted(ph.items())],rows=rows,examples=ex)
if __name__=='__main__':
    r=experiment();write('g128_ledger.json',r);print(r['stats'],r['period_hist'],flush=True)
