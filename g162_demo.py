"""Standard-library independent replay of G-162 certificates and ledger endpoints."""
from g162_neighborhood import *

def replay(root,trace):
    v=clone(root);gains=[];rules=collections.Counter();peak=len(v.agents)
    for pair in trace:
        p=potential3(v);rules[v.rewrite(*pair)]+=1;gains.append((potential3(v)-p)//3);peak=max(peak,len(v.agents))
    return v,gains,rules,peak

def demo():
    z=load('g162_phase.json');c=z['certificate'];u=clone(c['root']);root=clone(u);phase=None
    for j,p in enumerate(c['trace'],1):
        u.rewrite(*p)
        if j==c['phase_end']:phase=clone(u)
    assert u.state()==c['return_state'] and mapping(root,u);assert phase.state()==c['phase'] and canon(phase)==canon(clone(z['witness']['state']));assert potential3(phase)==51
    control=load('g162_controls.json');stats=collections.Counter();groups=[]
    for r in control['rows']:
        root=clone(r['root']);D=clone(r['donor']);O=set(D.agents);m,g,a,k=ledger(D,r['k']);assert (m,g,a,k)==((12,1,4,0) if not k else (14,2,5,1));assert len(r['missing'])==r['cuts'];codes=[]
        for t in r['trials']:
            v,gs,rs,peak=replay(root,t['trace']);assert v.state()==t['final'] and gs==t['gains'] and peak==t['peak'];assert rs=={'gamma-delta':m,'gamma-gamma':g,'delta-delta':a};assert gs.count(-3)==k and gs.count(-7)==0 and sum(gs)==17
            assert O in components(v) and mapping(D,sub(v,O));R=sub(v,set(v.agents)-O);assert len(R.agents)==len(root.agents) and mapping(root,R) is None;codes.append(canon(v));stats.update(trials=1,events=len(t['trace']),returns=0)
        assert len(set(codes))==1;v=clone(D)
        for p in r['continuation']:v.rewrite(*p);assert 12<=len(v.agents)<=52
        assert v.state()==r['continuation_final'] and not O&set(v.agents);stats.update(roots=1,continuation_steps=len(r['continuation']))
        groups.append(dict(k=k,cuts=r['cuts'],cross=r['cross'],initial=len(root.agents),daughter=len(D.agents),parent_inactive=inactive(root),remainder_inactive=inactive(R)))
    assert dict(stats)==control['totals'];neigh=load('g162_neighborhood.json');assert neigh['saturation']==[saturation(r) for r in control['rows']]
    verified=0
    for r in neigh['rows']:
        a=control['rows'][r['control_index']];P=clone(a['root']);D=clone(a['donor']);O=set(D.agents)
        for e in r['examples']:
            v,gs,rs,_=replay(P,e['trace']);assert v.state()==e['final'] and O in components(v) and mapping(D,sub(v,O));assert sum(gs)==17 and len(gs)==e['ledger'];assert mapping(P,sub(v,set(v.agents)-O)) is None;verified+=1
    return dict(phase=dict(population=len(phase.agents),potential=17,periods=c['return_periods'],events=len(c['trace']),certified_range=[12,52]),controls=dict(stats),groups=groups[::4],neighborhood_examples_replayed=verified,returning_constructor=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
