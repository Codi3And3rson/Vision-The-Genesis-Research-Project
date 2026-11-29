"""Fresh targeted roots, independent native classifications, and quotient controls."""
from g115_period import *
from g115_species import Species

def experiment():
    c=Counter();rows=[];examples=[]
    for n in (6,8,12,16):
        selected=0
        for u in target(n,60,115000+n):
            c['generated']+=1;s=Species(u);P=s.solve();balanced=sum(v for (m,g,d),v in P.items() if m==g+d and m);species=sum(v for (m,g,d),v in P.items() if m==2*g==2*d and m);c['balanced_options']+=balanced;c['species_balanced_options']+=species
            if not balanced:continue
            c['qualified']+=1
            if selected>=8:continue
            selected+=1;r=closure(u,8,128);c['closures']+=1;c[r['status']]+=1
            for k,v in r['stats'].items():c[k]+=v
            c['nodes']+=r['nodes'];c['longest']=max(c['longest'],r.get('longest',0))
            if r.get('example'):
                c['excursion_return_roots']+=1
                if len(examples)<4:examples.append(r['example'])
            p=path(u,steps=128,bound=128);v=clone(u);total=0
            for pair,w,rule in p['trace']:
                assert v.rewrite(*pair)==rule;total+=w;z,f,_=core_forest(v);assert len(f)==total;c['native_replay']+=1
            z,f,_=core_forest(v);assert canon(z)==canon(clone(p['terminal']));c['classification_'+p['status']]+=1
            if p['status']=='terminal':assert not v.active_pairs()
            if p['status']=='flow_growth':
                cy=mixed_cycle(v);assert cy;pop=len(v.agents)
                for _ in range(8):cy,pair=cycle_step(v,cy);c['growth_steps']+=1
                assert len(v.agents)==pop+16
            q=None
            if selected in (1,8) or r['status']=='cycle':
                q=quotient(u,limit=128,bound=40);c['unrestricted_'+q['status']]+=1
                if q['status']=='bounded_terminal':assert p['status']=='terminal'
            rows.append(dict(initial=u.state(),closure={k:v for k,v in r.items() if k!='example'},classification=p,unrestricted=q))
    return dict(stats=dict(c),rows=rows,examples=examples)
if __name__=='__main__':
    r=experiment();write('g115_fresh.json',r);print(r['stats'],flush=True)
