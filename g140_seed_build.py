"""Retain compact standard-library demonstration witnesses from full experiments."""
import json
from g140_fingerprint import template,weights
from g123_routing import fixed_transducer
from g119_period import phase_graph

def run():
    cores={r['id']:r for r in json.load(open('g136_cores.json'))['rows']};rows=json.load(open('g140_fingerprint.json'))['rows'];f=[]
    for r in rows:
        if r['parent'] not in ('72','371'):continue
        c=cores[r['parent']]['core'];s,tr,ks,*_=template(c);g=phase_graph(fixed_transducer(s[0],tr,{int(a):b for a,b in c['mapping'].items()}));a=next(a for a in r['attainments'] if a['phase']==0 and a['direction']==[-1,-2]);f.append(dict(parent=r['parent'],witness=c,weights=weights(ks,a['direction']),edges=list(g.edges(data='lag')),**a))
    two=json.load(open('g140_integrate.json'))['rows'];long=json.load(open('g140_chain.json'))['rows'];signals=[next(r for r in two if r['parent']=='264' and r['output_symbol']==s) for s in ('delta','gamma')];signals.append(next(r for r in long if len(r['symbols'])==4));return dict(fingerprints=f,signals=signals)
if __name__=='__main__':json.dump(run(),open('g140_seed.json','w'),indent=2)
