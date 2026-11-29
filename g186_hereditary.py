"""Regenerate the hereditary-payload transducer experiments."""
from g186_transducer import *
def run_heredity():
    rows=[]
    for label,P in [('g064',Universe.from_state(read('g064_results.json')['witnesses'][0]['initial'])),('g174',Universe.from_state(read('g174_daughters.json')['rows'][0]['root']))]:
        Q,r,_=quote3(P)
        for d in (1,2):
            z=trial_payload(Q,r,d,186700+d+len(P.agents),2);z.update(label=label,target=P.state());rows.append(z)
    return dict(rows=rows)
if __name__=='__main__':
    z=run_heredity();open('g186_hereditary.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
