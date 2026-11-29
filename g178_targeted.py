from g178_motifs import *
if __name__=='__main__':
    a=audit();print('audit',a,flush=True);save('g178_motif_audit.json',a)
    rows=[]
    for i,r in enumerate(load('g178_results.json')['rows']):
        P=clone(r['root']);T=clone(r['target']);z=fixed(P,T,tuple(r['q']),r['K'],178000+i,width=4,samples=8,policy='motif');rows.append(dict(label=r['label'],result=z));save('g178_targeted.json',dict(rows=rows));print(r['label'],z['backward_layers'],z['stats'],flush=True)
