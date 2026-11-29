"""Summarize retained G-200 evidence, not a fresh full experiment."""
from g200_research import *
def main():
    z=read('g200_redesign.json');b=z['branches'];o={}
    for g in ('active_edge','other_edges'):
        rr=[r for r in z['rows'] if r['group']==g];s=[(r,x,[b[i]['status'] for i in x['branches']]) for r in rr for x in r['splits']];p=[(r,x,y) for r,x,y in s if any(k in ('renewing','nonempty_normal') for k in y)]
        o[g]=dict(roots=len(rr),native_steps=sum(len(r['trace']) for r in rr),splits=len(s),persistent_events=len(p),persistent_roots=len({canon(ready(r['initial'])) for r,x,y in p}),shared=sum('unresolved' in y for r,x,y in p))
    a=read('g200_audit.json');o['audit']=a['stats'];o['recovery_28']=dict(prior=602,new=291,closed=893,final_mask=read('g200_masks.json')['rows'][0]['result']);o['recovery_12']=dict(cases=35,quotas=272,closed=272);o['lineage']={k:v for k,v in read('g200_lineage.json').items() if k!='arcs'};o['autonomous_reproduction']=False;print(json.dumps(o,indent=2))
if __name__=='__main__':main()
