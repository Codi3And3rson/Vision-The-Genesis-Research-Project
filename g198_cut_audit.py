from g198_research import *

def run():
    cs={r['case']['profile']:r['case'] for r in read('g197_evidence.json')['rows']};out=[]
    for name,cap in [('g198_recovery.json',900),('g198_deep.json',1600)]:
        for r in read(name)['rows']:
            c=cs[r['profile']];A,P=ready(c['A']),ready(c['parent'])
            for y in r['rows']:
                if y['cut'] is None:continue
                f,reg=frontier(A,y['frontier']['quota'],2400,3600);assert f==y['frontier'];z=exact_cut(f,reg,P,y['propagation'],cap);assert z==y['cut'];out.append(dict(profile=r['profile'],quota=f['quota'],status=z['status'],states=z['states'],trials=z['stats'].get('native_trials',0)))
    print('cut audit',len(out),sum(x['trials'] for x in out),flush=True);open('g198_cut_audit.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
if __name__=='__main__':run()
