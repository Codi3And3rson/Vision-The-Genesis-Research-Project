"""Independent local classification of the exceptional slack components."""
from g129_lineage import *
from g064_recurrence import matchings

def classify(u,p):
    v,z=transition(u,p);_,l=ledger_step(u,p);closed=len(u.wires)==3*len(u.agents);cs=z['components'];shape=None
    if not l['free_loss']:
        assert l['slack']==2*l['X']+l['Q']
        if l['slack']==0:assert all(c['splices']==1 and len(c['ends'])==2 and c['directed_inputs']>=1 for c in cs)
        if l['slack']==1:
            assert l['X']==0 and l['Q']==1
            assert len(cs)==2 and all(c['splices']==1 for c in cs)
            oo=[c for c in cs if len(c['ends'])==1 and c['directed_inputs']==1];ss=[c for c in cs if len(c['ends'])==2 and c['directed_inputs']>=1];assert len(oo)==len(ss)==1;shape='paired_open_local'
        if closed and l['slack']==2:
            assert l['X']==1 and l['Q']==0
            if len(cs)==1:
                c=cs[0];assert c['splices']==2 and len(c['ends'])==2 and c['directed_inputs'] in (1,2)
                shape='double_splice_return' if c['directed_output'] else 'double_splice_birth'
            else:
                assert len(cs)==2 and all(c['splices']==1 for c in cs)
                ex=[c for c in cs if not c['directed_inputs']];sat=[c for c in cs if len(c['ends'])==2 and c['directed_inputs']>=1];assert len(ex)==len(sat)==1
                assert len(ex[0]['ends']) in (0,2);shape='isolated_loop_loss' if not ex[0]['ends'] else 'defect_merge'
    return v,l,shape

def experiment():
    stats=Counter();hist=Counter();examples={}
    for kind in ('gamma','delta'):
        for n in (2,3,4):
            for tail in product(('gamma','delta'),repeat=n-2):
                ps=[(a,i) for a in range(1,n+1) for i in range(3) if (a,i) not in ((1,0),(2,0))]
                for ws in matchings(ps,n<4):
                    u=Universe(capacity=32,fuel=32)
                    for k in (kind,kind)+tail:u.new_agent(k)
                    u.connect((1,0),(2,0))
                    for x,y in ws:u.connect(x,y)
                    v,l,shape=classify(u,(1,2));stats['local_cases']+=1;stats['free_conserving']+=not l['free_loss'];stats['closed']+=len(u.wires)==3*len(u.agents)
                    if shape:
                        hist[shape]+=1;examples.setdefault(shape,dict(initial=u.state(),pair=[1,2],terminal=v.state(),ledger=l))
    return dict(stats=dict(stats),hist=dict(hist),examples=examples)
if __name__=='__main__':
    z=experiment();write('g129_local.json',z);print(z['stats'],z['hist'],flush=True)
