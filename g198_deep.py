from g198_research import *

def deep():
    out=[]
    for r in read('g197_evidence.json')['rows']:
        c=r['case'];A,P=ready(c['A']),ready(c['parent']);rr=[]
        for q in quotas(species(A),species(P),40):
            if sum(q)<=24:continue
            f,reg=frontier(A,q,2400,3600);pr=x=None
            if f['status']=='saturated':
                pr=propagate(f)
                if pr['status']=='open':x=exact_cut(f,reg,P,pr,1600)
            status='capped' if f['status']=='capped' else 'bounded_negative' if pr['status']=='quota_impossible' else x['status']
            rr.append(dict(frontier=f,propagation=pr,cut=x,status=status))
        out.append(dict(profile=c['profile'],branch=c['branch'],rows=rr));print(c['profile'],Counter(x['status'] for x in rr),[(x['frontier']['counts'],x['propagation'] and x['propagation']['status'],x['cut'] and x['cut']['states']) for x in rr],flush=True)
        open('g198_deep.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
if __name__=='__main__':deep()
