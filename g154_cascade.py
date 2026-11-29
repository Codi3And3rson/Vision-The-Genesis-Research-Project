"""All-binary finite cascades. The mirror companion geometry is constant across
matched source inputs; native relays establish successive tap connections."""
import json,collections,itertools,random
from pathlib import Path
from g154_binary import install_raw,normalize,mirror
from g152_cascade import with_matching,transform,trial
from g144_conditional import MATCHES,matching,present,contract
from g145_rendezvous import certificate,native
from g143_guard import clone,wires,cut,same,components
from g151_turnover import sub
from g064_recurrence import canon

def build(specs,b0,perms,data,seed):
    bs=[b0]
    for p in perms:bs.append(transform(bs[-1],p))
    u=clone(data['resource']);rid=set(u.agents);ends=data['ends'];stages=[]
    for i in reversed(range(len(specs))):
        s=specs[i];o=tuple(s['order']);p=with_matching(s['state'],o,bs[i]);perm=perms[i];u,ps,pids,tapids,rr,idx=install_raw(p,o,dict(resource=u.state(),ends=[ends[j] for j in perm]));assert idx==bs[i]
        taps=ps[::4];relays=[q for j,q in enumerate(ps) if j%4];output=relays[2::3]
        # Independent reflected companion expected after the two native tap splices.
        v=clone(p);m=MATCHES[idx]
        for a,b in m:v.rewrite(*sorted((o[a],o[b])))
        a,b=next((o[a],o[b]) for a,b in m if a==0 or b==0);edge=tuple(sorted((p.wires[a,2],p.wires[b,2])));assert v.wires[edge[0]]==edge[1]
        expected=mirror(v,edge,True)
        stages.insert(0,dict(index=i,template=s['parent'],frontier=s['frontier'],input=bs[i],output=bs[i+1],perm=perm,taps=taps,relays=relays,output_pairs=output,parent_ids=sorted(pids),expected=expected.state()))
        if i:
            for a,b in taps:cut(u,(a,0),(b,0))
            ends=[(a,0) for a in tapids]
    u.validate();assert len(components(u))==1;pending={q for s in stages for q in s['taps']+s['relays']};assert len(pending)==8*len(stages)
    ref,deps,topo=certificate(u,pending);assert same(ref,contract(u,pending)) and same(ref,native(u,pending)[0]);assert same(sub(ref,rid),clone(data['branches'][bs[-1]]['initial']));bound=data['branches'][bs[-1]]['root_bound']+2*len(pending);covered=set(rid)
    for i,s in enumerate(stages):
        ids=set(s['parent_ids']);assert not covered&ids;covered|=ids;assert all((a[0] in ids)==(b[0] in ids) for a,b in wires(ref));p=sub(ref,ids);assert canon(p)==canon(clone(s.pop('expected')))
        n=normalize(p,seed+i,4096,2048);assert n['status']=='empty',(i,s['template'],s['input'],n['status']);s['projection']=p.state();s['normalization']=n;s['bound']=len(ids)+2*n['hist'].get('gamma-delta',0);bound+=s['bound']
        if i:assert all(len(deps[q])==1 and next(iter(deps[q])) in stages[i-1]['output_pairs'] for q in s['taps'])
        else:assert all(not deps[q] for q in s['taps'])
    assert covered==set(ref.agents)
    return dict(root=u.state(),projection=ref.state(),stages=stages,branches=bs,resource_ids=sorted(rid),resource_bound=data['branches'][bs[-1]]['root_bound'],resource_recurrent_ceiling=data['branches'][bs[-1]]['recurrent_maximum'],bound=bound,dependencies=[[q,sorted(d)] for q,d in sorted(deps.items())],topological_order=topo)

def main():
    data=json.loads(Path('g144_branches.json').read_text());safe=json.loads(Path('g152_survey.json').read_text())['retiregood'];cores=json.loads(Path('g136_cores.json').read_text())['rows'];rows=[];I=(0,1,2,3);A=(0,2,1,3);B=(0,1,3,2);C=(1,2,0,3)
    def add(spec,b,ps,kind,hold=0):
        seed=154200+len(rows)*19;r=build(spec,b,ps,data,seed);r['kind']=kind;r['trials']=[trial(r,seed+1,after=64,hold=hold),trial(r,seed+2,after=64)];assert all(t['hold_steps']==hold for t in r['trials'][:1]);rows.append(r);print(kind,len(spec),r['branches'],r['bound'],[t['finish'] for t in r['trials']],flush=True)
    for depth in (1,2,4,6):
        for b in range(3):add([safe[i%4] for i in range(depth)],b,[I]*depth,'matched_copy',128 if depth>1 else 0)
    for depth in (2,4,6):
        for b in range(3):add([safe[(i+1)%4] for i in range(depth)],b,([A,B,C,I]*2)[:depth],'matched_transform')
    for c in cores:
        u=clone(c['min_state']);rng=random.Random(154004)
        while True:
            opts=[o for o in present(u) if all(u.wires[a,2][0] not in o for a in o)]
            if opts:break
            u.rewrite(*rng.choice(u.active_pairs()))
        o=opts[0];b=MATCHES.index(matching(u,o));add([dict(parent=c['id'],frontier=-1,state=u.state(),order=o)],b,[I],'recurrent_parent')
    # Confirm matched source roots differ only in four principal endpoints.
    groups=collections.defaultdict(list)
    for r in rows:
        if r['kind']!='recurrent_parent':groups[r['kind'],len(r['stages'])].append(r)
    checks=0
    for rs in groups.values():
        assert len(rs)==3
        for a,b in itertools.combinations(rs,2):
            x,y=clone(a['root']),clone(b['root']);ports={(z,0) for q in a['stages'][0]['taps'] for z in q};assert x.agents==y.agents and {p:q for p,q in x.wires.items() if p not in ports}=={p:q for p,q in y.wires.items() if p not in ports};checks+=1
    Path('g154_cascade.json').write_text(json.dumps(dict(rows=rows,matched_checks=checks),indent=2)+'\n');print('total',len(rows),'matched',checks,flush=True)
if __name__=='__main__':main()
